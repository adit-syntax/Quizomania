<<<<<<< HEAD
// MCQ Generator - Form Handling JavaScript

// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('mcq-form');
    const resultsArea = document.getElementById('results-area');
    const questionsContainer = document.getElementById('questions-container');
    const copyBtn = document.getElementById('copy-btn');
    const messageArea = document.getElementById('message-area');
    const documentUpload = document.getElementById('document_upload');
    const websiteUrl = document.getElementById('website_url');

    // Add form submission event listener
    form.addEventListener('submit', handleFormSubmit);

    // Add copy button event listener
    copyBtn.addEventListener('click', copyAllQuestions);

    /**
     * Handle form submission
     * @param {Event} event - Form submit event
     */
    async function handleFormSubmit(event) {
        // Prevent default form submission behavior
        event.preventDefault();

        // Clear previous errors
        clearErrors();
        clearMessages();

        // Extract form values
        const jobRole = document.getElementById('job_role').value.trim();
        const techStack = document.getElementById('tech_stack').value.trim();
        const experienceLevel = document.getElementById('experience_level').value;
        const numQuestions = document.getElementById('num_questions').value;

        // Validate all required fields are filled
        let isValid = true;

        if (!jobRole) {
            showFieldError('job_role', 'Job role is required');
            isValid = false;
        }

        if (!techStack) {
            showFieldError('tech_stack', 'Tech stack is required');
            isValid = false;
        }

        if (!experienceLevel) {
            showFieldError('experience_level', 'Experience level is required');
            isValid = false;
        }

        if (!numQuestions || parseInt(numQuestions) <= 0) {
            showFieldError('num_questions', 'Number of questions must be a positive number');
            isValid = false;
        }

        // If validation fails, stop submission
        if (!isValid) {
            showError('Please fill in all required fields');
            return;
        }

        // Disable submit button during processing
        const submitBtn = form.querySelector('button[type="submit"]');
        submitBtn.disabled = true;
        submitBtn.textContent = 'Generating...';

        try {
            // Handle file upload if file is selected
            let contentSource = null;
            let contentType = null;

            const file = documentUpload.files[0];
            const url = websiteUrl.value.trim();

            if (file) {
                // File upload takes precedence
                try {
                    const uploadResult = await handleFileUpload(file);
                    contentSource = uploadResult.extracted_text;
                    contentType = 'text';
                    showSuccess(`Content extracted from ${uploadResult.filename}`);
                } catch (error) {
                    showError(`File upload failed: ${error.message}`);
                    // Continue without content source
                }
            } else if (url) {
                // Handle URL input
                contentSource = url;
                contentType = 'url';
            }

            // Make POST request to /api/generate-mcq
            const requestBody = {
                job_role: jobRole,
                tech_stack: techStack,
                experience_level: experienceLevel,
                num_questions: parseInt(numQuestions)
            };

            // Add content source if available
            if (contentSource) {
                requestBody.content_source = contentSource;
                requestBody.content_type = contentType;
            }

            const response = await fetch('/api/generate-mcq', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(requestBody)
            });

            // Handle non-200 responses
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || `Server error: ${response.status}`);
            }

            // Parse response
            const data = await response.json();

            // Display questions
            renderQuestions(data.questions);
            showSuccess('Questions generated successfully!');

        } catch (error) {
            // Handle network errors and display error messages
            if (error.message.includes('Failed to fetch')) {
                showError('Unable to connect to server. Please check your connection.');
            } else {
                showError(error.message);
            }
        } finally {
            // Re-enable submit button
            submitBtn.disabled = false;
            submitBtn.textContent = 'Generate Questions';
        }
    }

    /**
     * Handle file upload
     * @param {File} file - File to upload
     * @returns {Promise<Object>} Upload result with extracted_text and filename
     */
    async function handleFileUpload(file) {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch('/api/upload-document', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'File upload failed');
        }

        return await response.json();
    }

    /**
     * Render questions in the results area
     * @param {Array} questions - Array of question objects
     */
    function renderQuestions(questions) {
        // Clear previous results
        questionsContainer.innerHTML = '';

        // Show results area
        resultsArea.style.display = 'block';

        // Loop through questions and create elements
        questions.forEach((question, index) => {
            const questionItem = document.createElement('div');
            questionItem.className = 'question-item';

            // Question number
            const questionNumber = document.createElement('div');
            questionNumber.className = 'question-number';
            questionNumber.textContent = `Question ${index + 1}`;

            // Question text
            const questionText = document.createElement('div');
            questionText.className = 'question-text';
            questionText.textContent = question.question;

            // Options list
            const optionsList = document.createElement('ul');
            optionsList.className = 'options-list';

            question.options.forEach((option) => {
                const optionItem = document.createElement('li');
                optionItem.className = 'option-item';
                optionItem.textContent = option;

                // Mark correct answer
                if (option === question.correct_answer) {
                    optionItem.classList.add('correct');
                }

                optionsList.appendChild(optionItem);
            });

            // Append all elements
            questionItem.appendChild(questionNumber);
            questionItem.appendChild(questionText);
            questionItem.appendChild(optionsList);

            questionsContainer.appendChild(questionItem);
        });

        // Show copy button
        copyBtn.style.display = 'block';

        // Scroll to results
        resultsArea.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    /**
     * Copy all questions to clipboard
     */
    async function copyAllQuestions() {
        try {
            const questions = questionsContainer.querySelectorAll('.question-item');
            let formattedText = 'MCQ Generator - Generated Questions\n';
            formattedText += '='.repeat(50) + '\n\n';

            questions.forEach((questionItem, index) => {
                const questionText = questionItem.querySelector('.question-text').textContent;
                const options = questionItem.querySelectorAll('.option-item');

                formattedText += `Question ${index + 1}: ${questionText}\n\n`;

                options.forEach((option, optIndex) => {
                    const optionText = option.textContent.replace('✓ ', '');
                    const prefix = String.fromCharCode(65 + optIndex); // A, B, C, D
                    const isCorrect = option.classList.contains('correct');
                    
                    formattedText += `${prefix}. ${optionText}`;
                    if (isCorrect) {
                        formattedText += ' ✓ (Correct Answer)';
                    }
                    formattedText += '\n';
                });

                formattedText += '\n' + '-'.repeat(50) + '\n\n';
            });

            // Use navigator.clipboard.writeText to copy
            await navigator.clipboard.writeText(formattedText);

            // Display success message
            showSuccess('Questions copied to clipboard!');

        } catch (error) {
            // Handle clipboard API errors
            if (!navigator.clipboard) {
                showError('Copy not supported in this browser');
            } else {
                showError('Failed to copy to clipboard');
            }
        }
    }

    /**
     * Show error message
     * @param {string} message - Error message to display
     */
    function showError(message) {
        showMessage(message, 'error');
    }

    /**
     * Show success message
     * @param {string} message - Success message to display
     */
    function showSuccess(message) {
        showMessage(message, 'success');
    }

    /**
     * Show message with specified type
     * @param {string} message - Message to display
     * @param {string} type - Message type (error, success, warning, info)
     */
    function showMessage(message, type) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}`;
        messageDiv.textContent = message;

        messageArea.appendChild(messageDiv);

        // Auto-remove message after 5 seconds
        setTimeout(() => {
            messageDiv.remove();
        }, 5000);
    }

    /**
     * Show inline field error
     * @param {string} fieldId - ID of the field
     * @param {string} message - Error message
     */
    function showFieldError(fieldId, message) {
        const field = document.getElementById(fieldId);
        const errorSpan = document.getElementById(`${fieldId}-error`);

        if (field) {
            field.classList.add('error');
        }

        if (errorSpan) {
            errorSpan.textContent = message;
            errorSpan.classList.add('show');
        }
    }

    /**
     * Clear all error messages
     */
    function clearErrors() {
        // Remove error class from all fields
        const fields = form.querySelectorAll('.error');
        fields.forEach(field => field.classList.remove('error'));

        // Hide all error messages
        const errorMessages = form.querySelectorAll('.error-message');
        errorMessages.forEach(msg => {
            msg.classList.remove('show');
            msg.textContent = '';
        });
    }

    /**
     * Clear all messages
     */
    function clearMessages() {
        messageArea.innerHTML = '';
    }
});
=======
// MCQ Generator - Form Handling JavaScript

// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('mcq-form');
    const resultsArea = document.getElementById('results-area');
    const questionsContainer = document.getElementById('questions-container');
    const copyBtn = document.getElementById('copy-btn');
    const messageArea = document.getElementById('message-area');
    const documentUpload = document.getElementById('document_upload');
    const websiteUrl = document.getElementById('website_url');

    // Add form submission event listener
    form.addEventListener('submit', handleFormSubmit);

    // Add copy button event listener
    copyBtn.addEventListener('click', copyAllQuestions);

    /**
     * Handle form submission
     * @param {Event} event - Form submit event
     */
    async function handleFormSubmit(event) {
        // Prevent default form submission behavior
        event.preventDefault();

        // Clear previous errors
        clearErrors();
        clearMessages();

        // Extract form values
        const jobRole = document.getElementById('job_role').value.trim();
        const techStack = document.getElementById('tech_stack').value.trim();
        const experienceLevel = document.getElementById('experience_level').value;
        const numQuestions = document.getElementById('num_questions').value;

        // Validate all required fields are filled
        let isValid = true;

        if (!jobRole) {
            showFieldError('job_role', 'Job role is required');
            isValid = false;
        }

        if (!techStack) {
            showFieldError('tech_stack', 'Tech stack is required');
            isValid = false;
        }

        if (!experienceLevel) {
            showFieldError('experience_level', 'Experience level is required');
            isValid = false;
        }

        if (!numQuestions || parseInt(numQuestions) <= 0) {
            showFieldError('num_questions', 'Number of questions must be a positive number');
            isValid = false;
        }

        // If validation fails, stop submission
        if (!isValid) {
            showError('Please fill in all required fields');
            return;
        }

        // Disable submit button during processing
        const submitBtn = form.querySelector('button[type="submit"]');
        submitBtn.disabled = true;
        submitBtn.textContent = 'Generating...';

        try {
            // Handle file upload if file is selected
            let contentSource = null;
            let contentType = null;

            const file = documentUpload.files[0];
            const url = websiteUrl.value.trim();

            if (file) {
                // File upload takes precedence
                try {
                    const uploadResult = await handleFileUpload(file);
                    contentSource = uploadResult.extracted_text;
                    contentType = 'text';
                    showSuccess(`Content extracted from ${uploadResult.filename}`);
                } catch (error) {
                    showError(`File upload failed: ${error.message}`);
                    // Continue without content source
                }
            } else if (url) {
                // Handle URL input
                contentSource = url;
                contentType = 'url';
            }

            // Make POST request to /api/generate-mcq
            const requestBody = {
                job_role: jobRole,
                tech_stack: techStack,
                experience_level: experienceLevel,
                num_questions: parseInt(numQuestions)
            };

            // Add content source if available
            if (contentSource) {
                requestBody.content_source = contentSource;
                requestBody.content_type = contentType;
            }

            const response = await fetch('/api/generate-mcq', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(requestBody)
            });

            // Handle non-200 responses
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || `Server error: ${response.status}`);
            }

            // Parse response
            const data = await response.json();

            // Display questions
            renderQuestions(data.questions);
            showSuccess('Questions generated successfully!');

        } catch (error) {
            // Handle network errors and display error messages
            if (error.message.includes('Failed to fetch')) {
                showError('Unable to connect to server. Please check your connection.');
            } else {
                showError(error.message);
            }
        } finally {
            // Re-enable submit button
            submitBtn.disabled = false;
            submitBtn.textContent = 'Generate Questions';
        }
    }

    /**
     * Handle file upload
     * @param {File} file - File to upload
     * @returns {Promise<Object>} Upload result with extracted_text and filename
     */
    async function handleFileUpload(file) {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch('/api/upload-document', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'File upload failed');
        }

        return await response.json();
    }

    /**
     * Render questions in the results area
     * @param {Array} questions - Array of question objects
     */
    function renderQuestions(questions) {
        // Clear previous results
        questionsContainer.innerHTML = '';

        // Show results area
        resultsArea.style.display = 'block';

        // Loop through questions and create elements
        questions.forEach((question, index) => {
            const questionItem = document.createElement('div');
            questionItem.className = 'question-item';

            // Question number
            const questionNumber = document.createElement('div');
            questionNumber.className = 'question-number';
            questionNumber.textContent = `Question ${index + 1}`;

            // Question text
            const questionText = document.createElement('div');
            questionText.className = 'question-text';
            questionText.textContent = question.question;

            // Options list
            const optionsList = document.createElement('ul');
            optionsList.className = 'options-list';

            question.options.forEach((option) => {
                const optionItem = document.createElement('li');
                optionItem.className = 'option-item';
                optionItem.textContent = option;

                // Mark correct answer
                if (option === question.correct_answer) {
                    optionItem.classList.add('correct');
                }

                optionsList.appendChild(optionItem);
            });

            // Append all elements
            questionItem.appendChild(questionNumber);
            questionItem.appendChild(questionText);
            questionItem.appendChild(optionsList);

            questionsContainer.appendChild(questionItem);
        });

        // Show copy button
        copyBtn.style.display = 'block';

        // Scroll to results
        resultsArea.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    /**
     * Copy all questions to clipboard
     */
    async function copyAllQuestions() {
        try {
            const questions = questionsContainer.querySelectorAll('.question-item');
            let formattedText = 'MCQ Generator - Generated Questions\n';
            formattedText += '='.repeat(50) + '\n\n';

            questions.forEach((questionItem, index) => {
                const questionText = questionItem.querySelector('.question-text').textContent;
                const options = questionItem.querySelectorAll('.option-item');

                formattedText += `Question ${index + 1}: ${questionText}\n\n`;

                options.forEach((option, optIndex) => {
                    const optionText = option.textContent.replace('✓ ', '');
                    const prefix = String.fromCharCode(65 + optIndex); // A, B, C, D
                    const isCorrect = option.classList.contains('correct');
                    
                    formattedText += `${prefix}. ${optionText}`;
                    if (isCorrect) {
                        formattedText += ' ✓ (Correct Answer)';
                    }
                    formattedText += '\n';
                });

                formattedText += '\n' + '-'.repeat(50) + '\n\n';
            });

            // Use navigator.clipboard.writeText to copy
            await navigator.clipboard.writeText(formattedText);

            // Display success message
            showSuccess('Questions copied to clipboard!');

        } catch (error) {
            // Handle clipboard API errors
            if (!navigator.clipboard) {
                showError('Copy not supported in this browser');
            } else {
                showError('Failed to copy to clipboard');
            }
        }
    }

    /**
     * Show error message
     * @param {string} message - Error message to display
     */
    function showError(message) {
        showMessage(message, 'error');
    }

    /**
     * Show success message
     * @param {string} message - Success message to display
     */
    function showSuccess(message) {
        showMessage(message, 'success');
    }

    /**
     * Show message with specified type
     * @param {string} message - Message to display
     * @param {string} type - Message type (error, success, warning, info)
     */
    function showMessage(message, type) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}`;
        messageDiv.textContent = message;

        messageArea.appendChild(messageDiv);

        // Auto-remove message after 5 seconds
        setTimeout(() => {
            messageDiv.remove();
        }, 5000);
    }

    /**
     * Show inline field error
     * @param {string} fieldId - ID of the field
     * @param {string} message - Error message
     */
    function showFieldError(fieldId, message) {
        const field = document.getElementById(fieldId);
        const errorSpan = document.getElementById(`${fieldId}-error`);

        if (field) {
            field.classList.add('error');
        }

        if (errorSpan) {
            errorSpan.textContent = message;
            errorSpan.classList.add('show');
        }
    }

    /**
     * Clear all error messages
     */
    function clearErrors() {
        // Remove error class from all fields
        const fields = form.querySelectorAll('.error');
        fields.forEach(field => field.classList.remove('error'));

        // Hide all error messages
        const errorMessages = form.querySelectorAll('.error-message');
        errorMessages.forEach(msg => {
            msg.classList.remove('show');
            msg.textContent = '';
        });
    }

    /**
     * Clear all messages
     */
    function clearMessages() {
        messageArea.innerHTML = '';
    }
});
>>>>>>> master
