from flask import request, jsonify
import base64
from PIL import Image
import io

class ImageRoutes:
    def __init__(self, app, state_manager):
        self.app = app
        self.state_manager = state_manager
        self.register_routes()

    def register_routes(self):
        self.app.add_url_rule('/upload_image', methods=['POST'], view_func=self.upload_image)

    def resize_image(self, image_bytes):
        
        image = Image.open(io.BytesIO(image_bytes))
        new_size = (int(image.width * 0.66), int(image.height * 0.66))
        image = image.resize(new_size)
        image_bytes = io.BytesIO()
        image.save(image_bytes, format='JPEG')
        return image_bytes.getvalue()
    
    def upload_image(self):
        try:
            if 'image' not in request.files:
                return jsonify({"error": "No image file provided"}), 400
            image_file = request.files['image']
            image_bytes = image_file.read() 
            
            image_bytes = self.resize_image(image_bytes)
            base64_image = base64.b64encode(image_bytes).decode('utf-8')
            self.state_manager.user_input.append({
                "type": "image_url", 
                "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"
                              }
            })
            print("Image uploaded")
            return jsonify({"message": "Image uploaded"})
        except Exception as e:
            return jsonify({"error": str(e)}), 500