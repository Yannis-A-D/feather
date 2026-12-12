use pyo3::prelude::*;
use std::fs;
use std::sync::{Arc, OnceLock};
use tiny_skia::{Pixmap, Transform};

// System fonts loaded once so <text> in SVGs renders (default Options has an empty font db).
static FONT_DB: OnceLock<Arc<usvg::fontdb::Database>> = OnceLock::new();

pub fn render_svg_str(
    pixmap: &mut Pixmap,
    svg_content: &str,
    x: f32,
    y: f32,
    target_width: Option<f32>,
    target_height: Option<f32>,
    canvas_transform: Transform,
) -> PyResult<()> {
    for v in [Some(x), Some(y), target_width, target_height].into_iter().flatten() {
        if !v.is_finite() {
            return Err(pyo3::exceptions::PyValueError::new_err(
                "SVG position and size must be finite numbers",
            ));
        }
    }
    if target_width.map_or(false, |v| v <= 0.0) || target_height.map_or(false, |v| v <= 0.0) {
        return Err(pyo3::exceptions::PyValueError::new_err(
            "SVG width/height must be positive",
        ));
    }

    let mut opt = usvg::Options::default();
    opt.fontdb = FONT_DB
        .get_or_init(|| {
            let mut db = usvg::fontdb::Database::new();
            db.load_system_fonts();
            Arc::new(db)
        })
        .clone();
    let tree = usvg::Tree::from_str(svg_content, &opt).map_err(|e| {
        pyo3::exceptions::PyValueError::new_err(format!("SVG parsing error: {}", e))
    })?;

    let orig_size = tree.size();
    let orig_w = orig_size.width();
    let orig_h = orig_size.height();

    // A single given dimension scales uniformly; both given stretch.
    let (sx, sy) = match (target_width, target_height) {
        (Some(tw), Some(th)) => (tw / orig_w, th / orig_h),
        (Some(tw), None) => (tw / orig_w, tw / orig_w),
        (None, Some(th)) => (th / orig_h, th / orig_h),
        (None, None) => (1.0, 1.0),
    };

    let ts = canvas_transform.pre_translate(x, y).pre_scale(sx, sy);
    resvg::render(&tree, ts, &mut pixmap.as_mut());
    Ok(())
}

pub fn render_svg_file(
    pixmap: &mut Pixmap,
    path: &str,
    x: f32,
    y: f32,
    target_width: Option<f32>,
    target_height: Option<f32>,
    canvas_transform: Transform,
) -> PyResult<()> {
    let content = fs::read_to_string(path).map_err(|e| {
        pyo3::exceptions::PyIOError::new_err(format!("Failed to read SVG file '{}': {}", path, e))
    })?;
    render_svg_str(pixmap, &content, x, y, target_width, target_height, canvas_transform)
}
