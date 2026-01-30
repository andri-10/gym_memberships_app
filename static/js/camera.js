document.addEventListener('DOMContentLoaded', function() {
    const startDateInput = document.getElementById('start_date');
    const endDateInput = document.getElementById('end_date');
    
    if (startDateInput && endDateInput) {
        startDateInput.valueAsDate = new Date();
        
        
        startDateInput.addEventListener('change', function() {
            const startDate = new Date(this.value);
            const endDate = new Date(startDate);
            endDate.setDate(endDate.getDate() + 30);
            endDateInput.valueAsDate = endDate;
        });
        
        
        const event = new Event('change');
        startDateInput.dispatchEvent(event);
    }
    const validateDates = function() {
        const startDate = new Date(startDateInput.value);
        const endDate = new Date(endDateInput.value);
        
        if (endDate < startDate) {
            endDateInput.setCustomValidity('Data e mbarimit nuk mund të jetë më herët se data e fillimit');
        } else {
            endDateInput.setCustomValidity('');
        }
    };
    
    startDateInput.addEventListener('change', validateDates);
    endDateInput.addEventListener('change', validateDates);
});

const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const photoPreview = document.getElementById('photo-preview');
const photoData = document.getElementById('photo_data');
const startCameraBtn = document.getElementById('start-camera');
const captureBtn = document.getElementById('capture');
const retakeBtn = document.getElementById('retake');

let stream = null;

startCameraBtn.addEventListener('click', async () => {
    try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = stream;
        video.style.display = 'block';
        startCameraBtn.style.display = 'none';
        captureBtn.style.display = 'inline-block';
    } catch (err) {
        alert('Error accessing camera: ' + err.message);
    }
});

captureBtn.addEventListener('click', () => {
    // Set canvas to a reasonable size (compress resolution)
    canvas.width = 640;
    canvas.height = 480;
    const context = canvas.getContext('2d');
    context.drawImage(video, 0, 0, 640, 480);
    
    // Compress to JPEG with 0.7 quality
    const imageData = canvas.toDataURL('image/jpeg', 0.7);
    photoData.value = imageData;
    photoPreview.src = imageData;
    photoPreview.style.display = 'block';
    
    video.style.display = 'none';
    captureBtn.style.display = 'none';
    retakeBtn.style.display = 'inline-block';
    
    // Stop camera
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
    }
});

retakeBtn.addEventListener('click', async () => {
    photoPreview.style.display = 'none';
    photoData.value = '';
    retakeBtn.style.display = 'none';
    
    try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true });
        video.srcObject = stream;
        video.style.display = 'block';
        captureBtn.style.display = 'inline-block';
    } catch (err) {
        alert('Error accessing camera: ' + err.message);
    }
});

// Set today's date as default for start date
document.getElementById('start_date').valueAsDate = new Date();

// Auto-calculate end date (30 days from start)
document.getElementById('start_date').addEventListener('change', function() {
    const startDate = new Date(this.value);
    const endDate = new Date(startDate);
    endDate.setDate(endDate.getDate() + 30);
    document.getElementById('end_date').valueAsDate = endDate;
});