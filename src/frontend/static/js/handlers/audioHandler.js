const audioHandler = {
    hasAudio: false,
    init: function() {
        this.recordButton = document.getElementById('record-button');
        this.recordButton.addEventListener('click', this.recordAudio.bind(this));
        
        // Initialize AudioRecorder without requesting permissions
        this.audioRecorder = new AudioRecorder();
    },

    recordAudio: async function() {
        if (this.recordButton.innerText === 'Record') {
            try {
                // Start recording
                this.recordButton.innerText = 'Stop';
                this.recordButton.classList.add('stop');
                await this.audioRecorder.startRecording();
            } catch (error) {
                console.error('Error starting recording:', error);
            }
        } else {
            try {
                const base64Audio = await this.audioRecorder.stopRecording();
                // Stop recording
                this.recordButton.innerText = 'Record';
                this.recordButton.classList.remove('stop');
                console.log('Recording stopped...');
                
                // Send base64 string as JSON
                const response = await fetch('/record', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        audio: base64Audio
                    })
                });

                const data = await response.json();

                this.hasAudio = true;
                console.log('Server response:', data);
            } catch (error) {
                console.error('Error stopping recording or sending data:', error);
            }
        }
    }
};