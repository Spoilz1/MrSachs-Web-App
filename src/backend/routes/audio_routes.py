from flask import jsonify

class AudioRoutes:
    def __init__(self, app, state_manager):
        self.app = app
        self.state_manager = state_manager
        self.register_routes()

    def register_routes(self):
        self.app.add_url_rule('/record', methods=['POST'], view_func=self.record)

    def record(self):
        try:
            if self.state_manager.recorder.is_recording():
                base64_audio = self.state_manager.recorder.stop_recording()
                self.state_manager.user_input.append({
                    "type": "input_audio",
                    "input_audio": {"data": base64_audio, "format": "wav"} 
                })
                return jsonify({"message": "Recording stopped"})
            else: 
                self.state_manager.recorder.start_recording()
                return jsonify({"message": "Recording started"})
        except Exception as e:
            return jsonify({"error": str(e)}), 500