from flask import request, jsonify

class ChatRoutes:
    def __init__(self, app, state_manager):
        self.app = app
        self.state_manager = state_manager
        self.register_routes()

    def register_routes(self):
        self.app.add_url_rule('/chat', methods=['POST'], view_func=self.chat)
        self.app.add_url_rule('/clear', methods=['POST'], view_func=self.clear)
        self.app.add_url_rule('/render_latex', methods=['POST'], view_func=self.render_latex)

    def chat(self):
        message = request.form.get('message')
        if message:
            self.state_manager.user_input.append({"type": "text", "text": message})

        if self.state_manager.user_input: 
            
            response = self.state_manager.agent.chat(self.state_manager.user_input)
            
            self.state_manager.clear_input()
        else: 
            response = 400
        
        if response == 'blank':
            return jsonify({"response": 400}), 200
        else:
            return jsonify({"response": response}), 200
    
    def clear(self): 
        self.state_manager.agent.clear_messages()
        self.state_manager.clear_input()
        return jsonify({"status": "success"})

    def render_latex(self):
        latex_code = request.form.get('latex_code')
        if (latex_code):
            return jsonify({"latex_code": latex_code}), 200
        else:
            return jsonify({"error": "No LaTeX code provided"}), 400