const imageHandler = {
    init: function() {
        this.uploadButton = document.getElementById('upload-button');
        this.messageInput = document.getElementById('message-input');
        this.uploadButton.addEventListener('click', this.openFileDialog.bind(this));
        this.messageInput.addEventListener('dragover', this.handleDragOver.bind(this));
        this.messageInput.addEventListener('drop', this.handleFileDrop.bind(this));
        document.addEventListener('paste', this.handlePaste.bind(this));
    },

    openFileDialog: function() {
        const input = document.createElement('input');
        input.type = 'file';
        input.accept = 'image/jpeg';
        input.onchange = this.uploadImage.bind(this);
        input.click();
    },

    handleDragOver: function(event) {
        event.preventDefault();
    },

    handleFileDrop: function(event) {
        event.preventDefault();
        const file = event.dataTransfer.files[0];
        if (file && file.type === 'image/jpeg') {
            this.uploadImage({ target: { files: [file] } });
        }
    },

    handlePaste: function(event) {
        const items = event.clipboardData.items;
        for (let i = 0; i < items.length; i++) {
            if (items[i].type.indexOf('image') !== -1) {
                const file = items[i].getAsFile();
                this.uploadImage({ target: { files: [file] } });
                break;
            }
        }
    },

    uploadImage: function(event) {
        const file = event.target.files[0];
        if (!file) {
            return;
        }

        const reader = new FileReader();
        reader.onload = function(e) {
            const imageUrl = e.target.result;
            messageHandler.add(`<img src="${imageUrl}" alt="Uploaded Image" style="max-width: 100%; height: auto;">`, 'user');

            // Convert image to JPEG bytes
            const img = new Image();
            img.src = imageUrl;
            img.onload = function() {
                const canvas = document.createElement('canvas');
                canvas.width = img.width;
                canvas.height = img.height;
                const ctx = canvas.getContext('2d');
                ctx.drawImage(img, 0, 0);
                canvas.toBlob(function(blob) {
                    const formData = new FormData();
                    formData.append('image', blob, 'image.jpg');
                    fetch('/upload_image', {
                        method: 'POST',
                        body: formData
                    })
                    .then(response => response.json())
                    .then(data => console.log(data))
                    .catch(error => console.error('Error:', error));
                }, 'image/jpeg');
            };
        };
        reader.readAsDataURL(file);
    },
};

