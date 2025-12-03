import io
import json
from PIL import Image

def get_image_description(vision_model, image_bytes: bytes) -> str:
    image = Image.open(io.BytesIO(image_bytes))
    prompt = (
        "Phân tích giao diện người dùng (UI) trong ảnh này. "
        "Mô tả chi tiết các thành phần chính, nút bấm, tab, menu, bảng, "
        "văn bản hiển thị và trạng thái (đang chọn, disabled, ...)."
    )
    resp = vision_model.generate_content([prompt, image])
    return resp.text


def get_ui_structure(vision_model, image_bytes: bytes):
    image = Image.open(io.BytesIO(image_bytes))
    prompt = """
    Bạn là công cụ phân tích giao diện người dùng.
    Hãy trả về JSON mô tả cấu trúc UI với format:
    {
      "screen_title": "<tiêu đề màn hình (nếu đoán được)>",
      "elements": [
        {
          "id": "<id_ngắn_không_dấu>",
          "type": "button|tab|textbox|label|icon|menu|table|checkbox|dropdown|other",
          "text": "<text hiển thị trên element (nếu có)>",
          "role": "primary_action|secondary_action|navigation|info|other",
          "state": "selected|disabled|normal|filled|empty|other"
        }
      ]
    }

    Chỉ trả về JSON hợp lệ, không thêm giải thích bên ngoài.
    """
    resp = vision_model.generate_content([prompt, image])
    raw = resp.text
    try:
        ui_json = json.loads(raw)
    except Exception:
        try:
            start = raw.index("{")
            end = raw.rindex("}") + 1
            ui_json = json.loads(raw[start:end])
        except Exception:
            ui_json = {
                "screen_title": "",
                "elements": []
            }
    return ui_json
