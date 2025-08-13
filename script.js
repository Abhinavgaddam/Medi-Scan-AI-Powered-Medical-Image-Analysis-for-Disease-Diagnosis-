function analyzeImage() {
    let fileInput = document.getElementById("uploadImage");
    if (fileInput.files.length === 0) {
        alert("Please upload an image first.");
        return;
    }

    let file = fileInput.files[0];
    let formData = new FormData();
    formData.append("file", file);

    // Show the uploaded image
    let imagePreview = document.getElementById("uploadedImage");
    imagePreview.src = URL.createObjectURL(file);

    fetch("http://127.0.0.1:5000/analyze", {
        method: "POST",
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        document.getElementById("prediction").innerHTML = `<b>Prediction:</b> ${data.prediction}`;
        document.getElementById("confidence").innerHTML = `<b>Confidence:</b> ${data.confidence}%`;
        document.getElementById("severity").innerHTML = `<b>Severity Level:</b> ${data.severity}`;
    })
    .catch(error => console.error("Error:", error));
}
