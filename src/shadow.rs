use crate::canvas::check_canvas_size;
use crate::filters;
use pyo3::prelude::*;
use tiny_skia::{Color, FillRule, Mask, Paint, PathBuilder, Pixmap, PixmapPaint, Rect, Transform};

pub fn render_drop_shadow_rect(
    dst: &mut Pixmap,
    x: f32,
    y: f32,
    w: f32,
    h: f32,
    rx: f32,
    ry: f32,
    blur_sigma: f32,
    offset_x: f32,
    offset_y: f32,
    color: Color,
    transform: Transform,
    mask: Option<&Mask>,
) -> PyResult<()> {
    if ![x, y, w, h, rx, ry, blur_sigma, offset_x, offset_y].iter().all(|v| v.is_finite()) {
        return Err(pyo3::exceptions::PyValueError::new_err(
            "Shadow parameters must be finite numbers (got NaN or infinity)",
        ));
    }
    if blur_sigma <= 0.0 && offset_x == 0.0 && offset_y == 0.0 {
        return Ok(());
    }
    if w <= 0.0 || h <= 0.0 {
        return Ok(());
    }

    // Compute the padded buffer size in f64 so huge inputs can't wrap u32.
    let pad_f64 = (blur_sigma.max(0.0) as f64 * 3.0).ceil().max(1.0) + 4.0;
    let sw_f = w.ceil() as f64 + pad_f64 * 2.0;
    let sh_f = h.ceil() as f64 + pad_f64 * 2.0;
    if sw_f > u32::MAX as f64 || sh_f > u32::MAX as f64 {
        return Err(pyo3::exceptions::PyValueError::new_err(
            "Shadow size/blur is too large",
        ));
    }
    let (sw, sh) = (sw_f as u32, sh_f as u32);
    check_canvas_size(sw, sh)?;
    let pad_f = pad_f64 as f32;

    let mut temp = match Pixmap::new(sw, sh) {
        Some(p) => p,
        None => return Ok(()),
    };

    let mut pb = PathBuilder::new();
    let sx = pad_f;
    let sy = pad_f;
    let right = sx + w;
    let bottom = sy + h;

    if rx > 0.0 || ry > 0.0 {
        let rx = rx.min(w / 2.0);
        let ry = ry.min(h / 2.0);
        let k = 0.552284749831f32;
        let dx = rx * (1.0 - k);
        let dy = ry * (1.0 - k);

        pb.move_to(sx + rx, sy);
        pb.line_to(right - rx, sy);
        pb.cubic_to(right - dx, sy, right, sy + dy, right, sy + ry);
        pb.line_to(right, bottom - ry);
        pb.cubic_to(right, bottom - dy, right - dx, bottom, right - rx, bottom);
        pb.line_to(sx + rx, bottom);
        pb.cubic_to(sx + dx, bottom, sx, bottom - dy, sx, bottom - ry);
        pb.line_to(sx, sy + ry);
        pb.cubic_to(sx, sy + dy, sx + dx, sy, sx + rx, sy);
        pb.close();
    } else {
        if let Some(rect) = Rect::from_xywh(sx, sy, w, h) {
            pb.push_rect(rect);
        }
    }

    if let Some(path) = pb.finish() {
        let mut paint = Paint::default();
        paint.anti_alias = true;
        paint.set_color(Color::WHITE);
        temp.fill_path(&path, &paint, FillRule::Winding, Transform::identity(), None);
    }

    // Apply fast gaussian blur to generate the soft diffused shadow
    let blurred = filters::fast_gaussian_blur(temp.data(), sw, sh, blur_sigma);

    // Modulate alpha and tint with the shadow color
    let mut shadow_pixmap = match Pixmap::new(sw, sh) {
        Some(p) => p,
        None => return Ok(()),
    };

    let cr = (color.red() * 255.0).round() as u32;
    let cg = (color.green() * 255.0).round() as u32;
    let cb = (color.blue() * 255.0).round() as u32;
    let ca = (color.alpha() * 255.0).round() as u32;

    let out_data = shadow_pixmap.data_mut();
    for i in 0..(sw * sh) as usize {
        let src_idx = i * 4;
        let coverage = blurred[src_idx + 3] as u32;
        if coverage > 0 {
            let a = (ca * coverage) / 255;
            let r = (cr * a) / 255;
            let g = (cg * a) / 255;
            let b = (cb * a) / 255;

            out_data[src_idx] = r as u8;
            out_data[src_idx + 1] = g as u8;
            out_data[src_idx + 2] = b as u8;
            out_data[src_idx + 3] = a as u8;
        }
    }

    // Draw shadow onto destination canvas
    let target_x = crate::canvas::pixmap_offset(x + offset_x - pad_f);
    let target_y = crate::canvas::pixmap_offset(y + offset_y - pad_f);

    let pp = PixmapPaint::default();
    dst.draw_pixmap(target_x, target_y, shadow_pixmap.as_ref(), &pp, transform, mask);
    Ok(())
}

pub fn render_drop_shadow_circle(
    dst: &mut Pixmap,
    cx: f32,
    cy: f32,
    radius: f32,
    blur_sigma: f32,
    offset_x: f32,
    offset_y: f32,
    color: Color,
    transform: Transform,
    mask: Option<&Mask>,
) -> PyResult<()> {
    let d = radius * 2.0;
    render_drop_shadow_rect(
        dst,
        cx - radius,
        cy - radius,
        d,
        d,
        radius,
        radius,
        blur_sigma,
        offset_x,
        offset_y,
        color,
        transform,
        mask,
    )
}
