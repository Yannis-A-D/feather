use fast_image_resize::images::{Image, ImageRef};
use fast_image_resize::{FilterType, PixelType, ResizeAlg, ResizeOptions, Resizer};
use pyo3::prelude::*;

pub fn parse_filter_type(filter_str: &str) -> PyResult<ResizeAlg> {
    let conv = |f| Ok(ResizeAlg::Convolution(f));
    match filter_str.to_lowercase().as_str() {
        // True nearest-neighbour (crisp pixel art); "box" stays an averaging filter.
        "nearest" | "nearest_neighbor" | "nearest_neighbour" => Ok(ResizeAlg::Nearest),
        "box" => conv(FilterType::Box),
        "bilinear" | "linear" | "triangle" => conv(FilterType::Bilinear),
        "catmull_rom" | "catmullrom" => conv(FilterType::CatmullRom),
        "bicubic" | "mitchell" => conv(FilterType::Mitchell),
        "lanczos3" | "lanczos" => conv(FilterType::Lanczos3),
        "gaussian" => conv(FilterType::Gaussian),
        _ => Err(pyo3::exceptions::PyValueError::new_err(format!(
            "Unknown resize filter '{}'. Supported: 'nearest', 'box', 'bilinear', 'bicubic', 'lanczos3', 'catmull_rom', 'gaussian'",
            filter_str
        ))),
    }
}

pub fn resize_rgba(
    src_data: &[u8],
    src_width: u32,
    src_height: u32,
    dst_width: u32,
    dst_height: u32,
    filter: ResizeAlg,
) -> PyResult<Vec<u8>> {
    if src_width == 0 || src_height == 0 || dst_width == 0 || dst_height == 0 {
        return Err(pyo3::exceptions::PyValueError::new_err(
            "Image dimensions must be non-zero",
        ));
    }
    crate::canvas::check_canvas_size(dst_width, dst_height)?;

    let src_ref = ImageRef::new(src_width, src_height, src_data, PixelType::U8x4)
        .map_err(|e| pyo3::exceptions::PyValueError::new_err(format!("Invalid src image: {}", e)))?;

    let mut dst_image = Image::new(dst_width, dst_height, PixelType::U8x4);
    let mut resizer = Resizer::new();
    // Pixmap data is already premultiplied; don't let the resizer premultiply again.
    let options = ResizeOptions::new().resize_alg(filter).use_alpha(false);

    resizer
        .resize(&src_ref, &mut dst_image, &options)
        .map_err(|e| pyo3::exceptions::PyRuntimeError::new_err(format!("Resize failed: {}", e)))?;

    Ok(dst_image.into_vec())
}
