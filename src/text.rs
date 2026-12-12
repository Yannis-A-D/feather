use fontdue::{Font as FdFont, FontSettings};
use pyo3::prelude::*;
use std::fs::File;
use std::io::Read;
use std::sync::{Arc, OnceLock};
use tiny_skia::{Color, FilterQuality, Mask, Pixmap, PixmapPaint, Transform};

/// Largest font size accepted; bigger sizes would rasterize multi-hundred-MB glyphs.
const MAX_FONT_SIZE: f32 = 8192.0;

/// Sizes <= 0 are allowed (they draw nothing, e.g. an animation at t=0); NaN/inf/huge are not.
pub fn check_font_size(size: f32) -> PyResult<()> {
    if size.is_finite() && size <= MAX_FONT_SIZE {
        Ok(())
    } else {
        Err(pyo3::exceptions::PyValueError::new_err(format!(
            "Font size must be a finite number <= {}, got {}",
            MAX_FONT_SIZE, size
        )))
    }
}

static DEFAULT_FONT: OnceLock<Option<Arc<FdFont>>> = OnceLock::new();

#[pyclass]
#[derive(Clone)]
pub struct Font {
    pub(crate) inner: Arc<FdFont>,
}

impl Font {
    pub fn get_default() -> PyResult<Self> {
        // Loaded once: re-reading and parsing the system font on every draw_text call is slow.
        DEFAULT_FONT
            .get_or_init(Self::find_default)
            .clone()
            .map(|inner| Font { inner })
            .ok_or_else(|| {
                pyo3::exceptions::PyRuntimeError::new_err(
                    "No default system font found. Please load a font explicitly with Font.load('path/to/font.ttf')",
                )
            })
    }

    fn find_default() -> Option<Arc<FdFont>> {
        // Try common system fonts across Windows, macOS, and Linux
        let candidates = [
            "C:\\Windows\\Fonts\\segoeui.ttf",
            "C:\\Windows\\Fonts\\arial.ttf",
            "C:\\Windows\\Fonts\\calibri.ttf",
            "/System/Library/Fonts/SFNS.ttf",
            "/Library/Fonts/Arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/TTF/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ];

        for path in candidates {
            if let Ok(mut file) = File::open(path) {
                let mut buffer = Vec::new();
                if file.read_to_end(&mut buffer).is_ok() {
                    if let Ok(font) = FdFont::from_bytes(buffer, FontSettings::default()) {
                        return Some(Arc::new(font));
                    }
                }
            }
        }
        None
    }
}

#[pymethods]
impl Font {
    #[new]
    pub fn new(data: &[u8]) -> PyResult<Self> {
        let font = FdFont::from_bytes(data, FontSettings::default()).map_err(|e| {
            pyo3::exceptions::PyValueError::new_err(format!("Failed to parse font data: {}", e))
        })?;
        Ok(Font {
            inner: Arc::new(font),
        })
    }

    #[staticmethod]
    pub fn load(path: &str) -> PyResult<Self> {
        let mut file = File::open(path).map_err(|e| {
            pyo3::exceptions::PyIOError::new_err(format!("Cannot open font file '{}': {}", path, e))
        })?;
        let mut buffer = Vec::new();
        file.read_to_end(&mut buffer).map_err(|e| {
            pyo3::exceptions::PyIOError::new_err(format!("Failed to read font file '{}': {}", path, e))
        })?;
        Self::new(&buffer)
    }

    #[staticmethod]
    pub fn default_font() -> PyResult<Self> {
        Self::get_default()
    }
}

pub fn measure_text_dimensions(
    font: &FdFont,
    text: &str,
    size: f32,
) -> (f32, f32) {
    if size <= 0.0 {
        return (0.0, 0.0);
    }
    let mut width = 0.0f32;
    let mut max_height = size;

    for ch in text.chars() {
        if ch == '\n' {
            continue;
        }
        let metrics = font.metrics(ch, size);
        width += metrics.advance_width;
        if metrics.height as f32 > max_height {
            max_height = metrics.height as f32;
        }
    }

    (width, max_height)
}

/// Draws text through tiny-skia so the canvas transform and clip mask apply.
pub fn draw_text_to_pixmap(
    pixmap: &mut Pixmap,
    font: &FdFont,
    text: &str,
    mut x: f32,
    y: f32,
    size: f32,
    color: Color,
    transform: Transform,
    mask: Option<&Mask>,
) {
    if size <= 0.0 {
        return;
    }
    let baseline_y = y + size * 0.8;
    let premul = color.premultiply().to_color_u8();
    let (cr, cg, cb, ca) = (
        premul.red() as u32,
        premul.green() as u32,
        premul.blue() as u32,
        premul.alpha() as u32,
    );

    let mut paint = PixmapPaint::default();
    if !transform.is_identity() {
        paint.quality = FilterQuality::Bilinear;
    }

    for ch in text.chars() {
        if ch == '\n' {
            continue;
        }

        let (metrics, bitmap) = font.rasterize(ch, size);
        let gx = crate::canvas::pixmap_offset(x + metrics.xmin as f32);
        let gy = crate::canvas::pixmap_offset(baseline_y - metrics.height as f32 - metrics.ymin as f32);
        x += metrics.advance_width;

        let Some(mut glyph) = Pixmap::new(metrics.width as u32, metrics.height as u32) else {
            continue; // whitespace / empty glyph
        };
        for (px, &coverage) in glyph.data_mut().chunks_exact_mut(4).zip(bitmap.iter()) {
            let cov = coverage as u32;
            px[0] = (cr * cov / 255) as u8;
            px[1] = (cg * cov / 255) as u8;
            px[2] = (cb * cov / 255) as u8;
            px[3] = (ca * cov / 255) as u8;
        }
        pixmap.draw_pixmap(gx, gy, glyph.as_ref(), &paint, transform, mask);
    }
}
