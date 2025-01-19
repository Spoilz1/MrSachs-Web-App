from flask import request, jsonify
import os
import base64

class AudioRoutes:
    def __init__(self, app, state_manager):
        self.app = app
        self.state_manager = state_manager
        self.register_routes()

    def register_routes(self):
        self.app.add_url_rule('/record', methods=['POST'], view_func=self.record)

    def record(self):
        try:
            data = request.get_json()

            print(data)

            if not data or 'audio' not in data:
                return jsonify({"error": "No audio data provided"}), 400
            
            # Data is already base64 string from frontend, no need to decode
            base64_audio = data['audio']
            
            self.state_manager.user_input.append({
                "type": "input_audio",
                "input_audio": {
                    "data": base64_audio,  # Keep as string, don't decode to bytes
                    "format": "wav"
                } 
            })
            
            return jsonify({"message": "Audio recorded successfully"})
        except Exception as e:
            print(f"Error processing audio: {e}")
            return jsonify({"error": str(e)}), 500
