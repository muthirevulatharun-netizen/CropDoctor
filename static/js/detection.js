/**
 * AgriVision AI - Disease Detection JavaScript
 */

document.addEventListener('DOMContentLoaded', () => {
    // Pre-select crop from URL query param (?crop=Tomato)
    const cropSelect = document.getElementById('crop_type');
    const urlParams = new URLSearchParams(window.location.search);
    const cropParam = urlParams.get('crop');
    if (cropParam && cropSelect) {
        for (const option of cropSelect.options) {
            if (option.value.toLowerCase() === cropParam.toLowerCase()) {
                option.selected = true;
                break;
            }
        }
    }

    const uploadZone = document.getElementById('uploadZone');
    const imageInput = document.getElementById('imageInput');
    const uploadContent = document.getElementById('uploadContent');
    const previewContent = document.getElementById('previewContent');
    const imagePreview = document.getElementById('imagePreview');
    const removeImage = document.getElementById('removeImage');
    const predictBtn = document.getElementById('predictBtn');
    const detectForm = document.getElementById('detectForm');
    const loadingOverlay = document.getElementById('loadingOverlay');
    const cameraBtn = document.getElementById('cameraBtn');
    const cameraModal = document.getElementById('cameraModal');
    const cameraVideo = document.getElementById('cameraVideo');
    const cameraCanvas = document.getElementById('cameraCanvas');
    const captureBtn = document.getElementById('captureBtn');
    const closeCameraBtn = document.getElementById('closeCameraBtn');

    let stream = null;

    // Click to upload
    uploadZone.addEventListener('click', (e) => {
        if (e.target.closest('#removeImage')) return;
        imageInput.click();
    });

    // File selection
    imageInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) showPreview(e.target.files[0]);
    });

    // Drag and drop
    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.classList.add('dragover');
    });
    uploadZone.addEventListener('dragleave', () => uploadZone.classList.remove('dragover'));
    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            imageInput.files = e.dataTransfer.files;
            showPreview(e.dataTransfer.files[0]);
        }
    });

    // Remove image
    removeImage.addEventListener('click', (e) => {
        e.stopPropagation();
        resetUpload();
    });

    function showPreview(file) {
        if (!file.type.startsWith('image/')) {
            alert('Please select an image file.');
            return;
        }
        const reader = new FileReader();
        reader.onload = (e) => {
            imagePreview.src = e.target.result;
            uploadContent.style.display = 'none';
            previewContent.style.display = 'block';
            predictBtn.disabled = false;
        };
        reader.readAsDataURL(file);
    }

    function resetUpload() {
        imageInput.value = '';
        imagePreview.src = '';
        uploadContent.style.display = 'block';
        previewContent.style.display = 'none';
        predictBtn.disabled = true;
    }

    // Form submission with loading
    detectForm.addEventListener('submit', () => {
        loadingOverlay.style.display = 'flex';
        predictBtn.disabled = true;
    });

    // Camera support
    cameraBtn.addEventListener('click', async () => {
        try {
            stream = await navigator.mediaDevices.getUserMedia({
                video: { facingMode: 'environment', width: { ideal: 1280 }, height: { ideal: 720 } }
            });
            cameraVideo.srcObject = stream;
            cameraModal.style.display = 'flex';
        } catch (err) {
            alert('Camera access denied or not available. Please upload an image instead.');
        }
    });

    captureBtn.addEventListener('click', () => {
        const ctx = cameraCanvas.getContext('2d');
        cameraCanvas.width = cameraVideo.videoWidth;
        cameraCanvas.height = cameraVideo.videoHeight;
        ctx.drawImage(cameraVideo, 0, 0);

        cameraCanvas.toBlob((blob) => {
            const file = new File([blob], 'camera_capture.jpg', { type: 'image/jpeg' });
            const dt = new DataTransfer();
            dt.items.add(file);
            imageInput.files = dt.files;
            showPreview(file);
            closeCamera();
        }, 'image/jpeg', 0.85);
    });

    closeCameraBtn.addEventListener('click', closeCamera);

    function closeCamera() {
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
            stream = null;
        }
        cameraModal.style.display = 'none';
    }
});
