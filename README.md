# Local Photo Watermark / 本地照片水印

An early-stage, local-first Python utility for adding readable text watermarks to field-service photographs. It is a small, standalone component inspired by practical pest-control and environmental service documentation, not the complete Qianshan field-service platform.

## Why this project exists

Field teams often need to label photos with site descriptions, work notes or other manually supplied information. A small local tool avoids uploading images to third-party servers, preserves the original photo, and provides a reproducible workflow for preparing report images.

The current repository contains the watermark utility, synthetic examples and automated regression tests. It is at an early stage; no adoption numbers or production deployment claims are made for the public tool.

## Features

- Add 1–3 lines of user-supplied text to a still JPEG or PNG image, at any of the four corners.
- Choose a local font for Chinese or other non-ASCII characters.
- Process images locally with Python and Pillow; the tool requires no network connection at runtime.
- Write a new image without overwriting the input or an existing output.
- Do not copy original EXIF metadata (including GPS information) into the generated image. Manually entered information remains visible in the pixels.

This is not a tamper-proof timestamp, camera authentication, or photograph-verification tool.

## Quick start

Python 3.10 or newer is required. Installation of dependencies requires network access or a locally available package.

```sh
python -m pip install -r requirements.txt
python watermark.py examples/input.png preview.png --text "Demo site A" --text "Sample only"
```

Choose a corner with `--corner top-right`. For non-ASCII text, provide a font that supports the relevant characters using `--font`. Use a new output filename.

### Example

| Original (synthetic) | Watermarked output |
| --- | --- |
| ![Synthetic input](examples/input.png) | ![Example output](examples/result.png) |

## Testing and maintenance

```sh
python -m unittest -v
```

The automated tests check watermark placement and image dimensions, preservation of the original file, removal of original EXIF metadata, and refusal to overwrite existing files.

On 2026-12-29, all three tests passed in an isolated Python environment with Pillow 13.0.0. See [CHANGELOG.md](CHANGELOG.md) for verifiable project changes.

### Planned directions

The public project can be improved through reproducible bug reports, additional tests for image formats and fonts, cross-platform checks, dependency review, and documented releases. Codex can assist the maintainer with code review, regression tests, issue triage and release preparation. These are planned maintenance areas, not features already implemented.

No proprietary business code, credentials, customer records, or real field photographs are included in this repository. For reports of bugs, provide a minimal synthetic example instead of private images or customer data.

## 中文说明

本工具为现场工作照片添加自定义水印。支持 PNG、JPEG 静态照片，可选择照片四角、输入 1–3 行文字；图片仅在本机处理，不覆写原图或已有输出，不复制原始 EXIF 数据（含 GPS）。主动填写在水印中的地址等文字仍会显示，不具备防篡改或照片验真能力。

安装 Python 3.10 及以上版本，通过上述命令安装 Pillow 并运行。中文水印需指定带中文字形的本机字体，例如 Windows 系统：

```powershell
py watermark.py examples/input.png preview-zh.png --text "示例点位 A" --text "虚构记录" --font "C:/Windows/Fonts/msyh.ttc"
```

`examples/` 内图片均为人工生成的示意，不含真实客户信息。运行 `python -m unittest -v` 可复现现有测试。后续维护方向为提升跨平台兼容性、补充自动化测试、文档和版本更新记录。

## License / 许可证

A separate open-source license has not yet been selected. Please do not assume permission for redistribution or relicensing until the maintainer publishes the license terms.
