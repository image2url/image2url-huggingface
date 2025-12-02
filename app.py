import os
import mimetypes
from typing import Tuple

import gradio as gr
import requests

MAX_FILE_SIZE = 2 * 1024 * 1024  # 2 MB
DEFAULT_API_URL = os.getenv("IMAGE2URL_API_URL", "https://www.image2url.com/api/upload")
REQUEST_TIMEOUT = float(os.getenv("IMAGE2URL_API_TIMEOUT", "20"))
USER_AGENT = os.getenv(
    "IMAGE2URL_USER_AGENT",
    "image2url-hf-space/1.0 (+https://www.image2url.com)",
)


def upload_image(image_path: str, api_url: str) -> Tuple[str, str, str, str, str, str]:
    if not image_path:
        raise gr.Error("Please upload an image first.")

    api_url = api_url.strip()
    if not api_url.startswith("http"):
        raise gr.Error("API endpoint must start with http or https.")

    if not os.path.exists(image_path):
        raise gr.Error("Could not read the uploaded file.")

    file_size = os.path.getsize(image_path)
    if file_size > MAX_FILE_SIZE:
        raise gr.Error("File size exceeds the 2 MB limit.")

    mime_type = mimetypes.guess_type(image_path)[0] or "application/octet-stream"
    file_name = os.path.basename(image_path)

    with open(image_path, "rb") as file_handle:
        files = {
            "file": (file_name, file_handle, mime_type),
        }
        try:
            response = requests.post(
                api_url,
                files=files,
                timeout=REQUEST_TIMEOUT,
                headers={"User-Agent": USER_AGENT},
            )
        except requests.exceptions.RequestException as exc:
            raise gr.Error(f"Upload failed: {exc}") from exc

    try:
        data = response.json()
    except ValueError:
        raise gr.Error(f"Unexpected response ({response.status_code}): {response.text[:200]}")

    if response.status_code >= 400 or not data.get("success", True):
        message = data.get("error") or data.get("message") or f"Upload failed with status {response.status_code}"
        raise gr.Error(message)

    url = data.get("url")
    if not url:
        raise gr.Error("Upload succeeded but no URL was returned.")

    preview_html = (
        "<div style='display:flex; justify-content:center; margin-top:8px;'>"
        f"<img src=\"{url}\" alt=\"Uploaded image\" "
        "style=\"max-width:100%; height:auto; border-radius:12px; border:1px solid #e5e7eb\" "
        "loading=\"lazy\"/>"
        "</div>"
    )
    markdown_snippet = f"![image]({url})"
    html_snippet = f'<img src="{url}" alt="Uploaded image" />'
    bbcode_snippet = f"[img]{url}[/img]"
    status = f"Uploaded **{file_name}** ({file_size / 1024:.1f} KB)"

    return status, preview_html, url, markdown_snippet, html_snippet, bbcode_snippet


with gr.Blocks(
    title="Image2URL - Hugging Face Space",
    css=".gradio-container {max-width: 900px; margin: auto;}",
    fill_height=True,
    theme=gr.themes.Soft(),
) as demo:
    gr.Markdown(
        """
        # Image2URL - Image to CDN URL
        Upload an image (<=2 MB) and get a permanent, shareable URL plus ready-to-copy snippets.
        The upload is powered by [image2url.com](https://www.image2url.com/api/upload).
        """
    )

    with gr.Row():
        image_input = gr.Image(
            label="Upload image (drag/drop or paste)",
            type="filepath",
            sources=["upload", "clipboard"],
            height=320,
        )
        api_input = gr.Textbox(
            label="API endpoint",
            value=DEFAULT_API_URL,
            info="Override if you self-host the Image2URL API.",
        )

    submit = gr.Button("Convert to URL", variant="primary")
    status_box = gr.Markdown("")
    preview_box = gr.HTML()

    url_box = gr.Textbox(
        label="CDN URL",
        interactive=False,
        show_copy_button=True,
    )
    markdown_box = gr.Textbox(
        label="Markdown snippet",
        interactive=False,
        show_copy_button=True,
    )
    html_box = gr.Textbox(
        label="HTML snippet",
        interactive=False,
        show_copy_button=True,
    )
    bbcode_box = gr.Textbox(
        label="BBCode snippet",
        interactive=False,
        show_copy_button=True,
    )

    submit.click(
        upload_image,
        inputs=[image_input, api_input],
        outputs=[status_box, preview_box, url_box, markdown_box, html_box, bbcode_box],
    )

    gr.Markdown(
        """
        **Tips**
        - Max size: 2 MB. Use a compressor before uploading if needed.
        - Supported: JPG, PNG, GIF, WebP. The API rejects non-image types.
        - Keep sensitive content offline; this is a public CDN link.
        """
    )

demo.queue(max_size=4)

if __name__ == "__main__":
    demo.launch()
