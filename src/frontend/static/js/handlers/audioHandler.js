const audioHandler = {
    init: function() {
        this.recordButton = document.getElementById('record-button');
        this.recordButton.addEventListener('click', this.recordAudio.bind(this));
    },

    recordAudio: function() {
        if (this.recordButton.innerText === 'Record') {
            this.recordButton.innerText = 'Stop';
            this.recordButton.classList.add('stop');
        } else {
            this.recordButton.innerText = 'Record';
            this.recordButton.classList.remove('stop');
        }
        fetch('/record', {
            method: 'POST'
        })
        .then(response => response.json())
        .then(data => console.log(data))
        .catch(error => console.error('Error:', error));
    }
};