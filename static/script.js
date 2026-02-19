document.addEventListener('DOMContentLoaded', () => {
    const fileInput = document.getElementById('fileInput');
    const imagePreview = document.getElementById('imagePreview');
    const analyzeForm = document.getElementById('analyzeForm');
    const loadingModal = new bootstrap.Modal(document.getElementById('loadingModal'));

    // Image Preview
    fileInput.addEventListener('change', function() {
        const file = this.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = function(e) {
                imagePreview.src = e.target.result;
                imagePreview.classList.remove('d-none');
            }
            reader.readAsDataURL(file);
        } else {
            imagePreview.classList.add('d-none');
        }
    });

    // Form Submit
    analyzeForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const file = fileInput.files[0];
        const locationCoords = document.getElementById('location').value;
        if (!file) {
            alert("Please select an image first.");
            return;
        }

        // Show loading spinner
        loadingModal.show();

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error('Analysis failed');
            }

            const data = await response.json();
            
            // Save data to localStorage for the results page
            localStorage.setItem('analysisResult', JSON.stringify(data));
            localStorage.setItem('userLocation', locationCoords);

            // Redirect to results page
            setTimeout(() => {
                loadingModal.hide();
                window.location.href = '/result';
            }, 500); // 500ms delay for smoother UI transition

        } catch (error) {
            console.error(error);
            loadingModal.hide();
            alert("An error occurred during analysis. Please try again.");
        }
    });
});
