// ==========================================
// INTEXUS - Frontend Application
// ==========================================

// FastAPI backend
const API_URL = "http://127.0.0.1:8000";


// ==========================================
// GET HTML ELEMENTS
// ==========================================

const questionForm = document.getElementById("question-form");
const questionInput = document.getElementById("question");
const submitButton = document.getElementById("submit-button");

const loadingMessage = document.getElementById("loading");
const errorMessage = document.getElementById("error-message");

const answerSection = document.getElementById("answer-section");
const answerBox = document.getElementById("answer");

const sourcesSection = document.getElementById("sources-section");
const sourcesList = document.getElementById("sources-list");

const feedbackSection = document.getElementById("feedback-section");
const feedbackYes = document.getElementById("feedback-yes");
const feedbackNo = document.getElementById("feedback-no");

const reviewMessage = document.getElementById("review-message");


// ==========================================
// CURRENT QUESTION
// ==========================================

let currentQuestion = "";


// ==========================================
// CURRENT ANSWER
// ==========================================

let currentAnswer = "";


// ==========================================
// CHECK REQUIRED ELEMENTS
// ==========================================

if (!questionForm) {
    console.error("Question form not found.");
}

if (!questionInput) {
    console.error("Question input not found.");
}

if (!submitButton) {
    console.error("Submit button not found.");
}


// ==========================================
// QUESTION FORM SUBMIT
// ==========================================

questionForm.addEventListener(
    "submit",
    async function (event) {

        event.preventDefault();

        const question = questionInput.value.trim();


        // ======================================
        // EMPTY QUESTION
        // ======================================

        if (!question) {

            showError(
                "Please enter a question."
            );

            questionInput.focus();

            return;
        }


        // ======================================
        // SAVE CURRENT QUESTION
        // ======================================

        currentQuestion = question;

        currentAnswer = "";


        // ======================================
        // RESET PREVIOUS RESULTS
        // ======================================

        hideError();
        hideAnswer();
        hideSources();
        hideReviewMessage();

        resetFeedback();


        // ======================================
        // SHOW LOADING
        // ======================================

        showLoading();

        submitButton.disabled = true;

        submitButton.textContent = "Processing...";


        try {

            // ==================================
            // SEND QUESTION TO FASTAPI
            // ==================================

            console.log(
                "Sending question to API..."
            );

            const response = await fetch(
                `${API_URL}/api/ask`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        question: question
                    })
                }
            );


            // ==================================
            // READ RESPONSE
            // ==================================

            const data = await response.json();

            console.log(
                "API Response:",
                data
            );


            // ==================================
            // HTTP ERROR
            // ==================================

            if (!response.ok) {

                const errorDetail =
                    data.detail ||
                    "Server returned an error.";

                throw new Error(
                    errorDetail
                );
            }


            // ==================================
            // SAVE ANSWER
            // ==================================

            currentAnswer =
                data.answer || "";


            // ==================================
            // DISPLAY ANSWER
            // ==================================

            if (data.answer) {

                showAnswer(
                    data.answer
                );

            } else {

                showAnswer(
                    "No answer was returned by the server."
                );
            }


            // ==================================
            // DISPLAY SOURCES
            // ==================================

            if (
                data.sources &&
                Array.isArray(data.sources) &&
                data.sources.length > 0
            ) {

                showSources(
                    data.sources
                );

            } else {

                hideSources();
            }


            // ==================================
            // REVIEW STATUS
            // ==================================

            if (
                data.review_required === true ||
                data.status === "pending_review" ||
                data.status === "review_required"
            ) {

                showReviewMessage();
            }


        } catch (error) {

            console.error(
                "Question API Error:",
                error
            );


            // ==================================
            // CONNECTION ERROR
            // ==================================

            if (
                error.name === "TypeError" ||
                error.message.includes(
                    "Failed to fetch"
                )
            ) {

                showError(
                    "FastAPI server se connection nahi ho saka. " +
                    "Please make sure the backend server is running."
                );

            } else {

                showError(
                    error.message ||
                    "Something went wrong. Please try again."
                );
            }


        } finally {

            // ==================================
            // STOP LOADING
            // ==================================

            hideLoading();

            submitButton.disabled = false;

            submitButton.textContent =
                "Ask Question";
        }

    }
);


// ==========================================
// SHOW LOADING
// ==========================================

function showLoading() {

    if (loadingMessage) {
        loadingMessage.classList.remove("hidden");
    }
}


// ==========================================
// HIDE LOADING
// ==========================================

function hideLoading() {

    if (loadingMessage) {
        loadingMessage.classList.add("hidden");
    }
}


// ==========================================
// SHOW ERROR
// ==========================================

function showError(message) {

    if (!errorMessage) {
        return;
    }

    errorMessage.textContent = message;

    errorMessage.classList.remove("hidden");
}


// ==========================================
// HIDE ERROR
// ==========================================

function hideError() {

    if (!errorMessage) {
        return;
    }

    errorMessage.textContent = "";

    errorMessage.classList.add("hidden");
}


// ==========================================
// SHOW ANSWER
// ==========================================

function showAnswer(answer) {

    if (!answerBox || !answerSection) {
        return;
    }

    answerBox.textContent = answer;

    answerSection.classList.remove("hidden");
}


// ==========================================
// HIDE ANSWER
// ==========================================

function hideAnswer() {

    if (!answerBox || !answerSection) {
        return;
    }

    answerBox.textContent = "";

    answerSection.classList.add("hidden");
}


// ==========================================
// SHOW SOURCES
// ==========================================

function showSources(sources) {

    if (!sourcesList || !sourcesSection) {
        return;
    }

    sourcesList.innerHTML = "";


    if (!sources || sources.length === 0) {

        hideSources();

        return;
    }


    sources.forEach(
        function (source) {

            const listItem =
                document.createElement("li");


            // ==================================
            // SOURCE IS STRING
            // ==================================

            if (
                typeof source === "string"
            ) {

                listItem.textContent =
                    source;

                sourcesList.appendChild(
                    listItem
                );

                return;
            }


            // ==================================
            // SOURCE IS OBJECT
            // ==================================

            if (
                typeof source === "object" &&
                source !== null
            ) {

                const title =
                    source.title ||
                    source.name ||
                    "ITNEXUS Source";


                // Create source title
                const titleElement =
                    document.createElement(
                        "strong"
                    );

                titleElement.textContent =
                    title;


                // ==================================
                // SOURCE LINK
                // ==================================

                if (source.source_url) {

                    const link =
                        document.createElement(
                            "a"
                        );

                    link.href =
                        source.source_url;

                    link.textContent =
                        " Open Source";

                    link.target =
                        "_blank";

                    link.rel =
                        "noopener noreferrer";


                    listItem.appendChild(
                        titleElement
                    );

                    listItem.appendChild(
                        document.createTextNode(
                            " - "
                        )
                    );

                    listItem.appendChild(
                        link
                    );

                } else {

                    listItem.appendChild(
                        titleElement
                    );
                }


                // ==================================
                // SIMILARITY SCORE
                // ==================================

                if (
                    source.similarity !== undefined
                ) {

                    const similarity =
                        document.createElement(
                            "small"
                        );

                    similarity.textContent =
                        ` (Similarity: ${source.similarity})`;

                    listItem.appendChild(
                        similarity
                    );
                }


                // ==================================
                // DATABASE ID
                // ==================================

                if (
                    source.id !== undefined
                ) {

                    const idText =
                        document.createElement(
                            "small"
                        );

                    idText.textContent =
                        ` [ID: ${source.id}]`;

                    listItem.appendChild(
                        idText
                    );
                }


                sourcesList.appendChild(
                    listItem
                );
            }

        }
    );


    sourcesSection.classList.remove(
        "hidden"
    );
}


// ==========================================
// HIDE SOURCES
// ==========================================

function hideSources() {

    if (!sourcesList || !sourcesSection) {
        return;
    }

    sourcesList.innerHTML = "";

    sourcesSection.classList.add(
        "hidden"
    );
}


// ==========================================
// SHOW REVIEW MESSAGE
// ==========================================

function showReviewMessage() {

    if (!reviewMessage) {
        return;
    }

    reviewMessage.classList.remove(
        "hidden"
    );
}


// ==========================================
// HIDE REVIEW MESSAGE
// ==========================================

function hideReviewMessage() {

    if (!reviewMessage) {
        return;
    }

    reviewMessage.classList.add(
        "hidden"
    );
}


// ==========================================
// SEND FEEDBACK TO FASTAPI
// ==========================================

async function sendFeedback(
    feedback
) {

    // ======================================
    // CHECK QUESTION
    // ======================================

    if (!currentQuestion) {

        showError(
            "No question available for feedback."
        );

        return false;
    }


    try {

        console.log(
            "Sending feedback:",
            feedback
        );


        // ==================================
        // POST FEEDBACK
        // ==================================

        const response = await fetch(
            `${API_URL}/api/feedback`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({

                    question:
                        currentQuestion,

                    answer:
                        currentAnswer,

                    feedback:
                        feedback
                })
            }
        );


        // ==================================
        // READ RESPONSE
        // ==================================

        const data =
            await response.json();

        console.log(
            "Feedback API Response:",
            data
        );


        // ==================================
        // HTTP ERROR
        // ==================================

        if (!response.ok) {

            throw new Error(
                data.detail ||
                "Feedback submission failed."
            );
        }


        // ==================================
        // CHECK BACKEND STATUS
        // ==================================

        if (
            data.status !== "success"
        ) {

            throw new Error(
                data.message ||
                "Feedback was not accepted."
            );
        }


        console.log(
            "Feedback submitted successfully."
        );


        return true;


    } catch (error) {

        console.error(
            "Feedback API Error:",
            error
        );


        showError(
            "Feedback submit nahi ho saka. " +
            "Please check that FastAPI is running."
        );


        return false;
    }
}


// ==========================================
// FEEDBACK - YES
// ==========================================

if (feedbackYes) {

    feedbackYes.addEventListener(
        "click",
        async function () {

            // Prevent multiple clicks
            feedbackYes.disabled = true;

            if (feedbackNo) {
                feedbackNo.disabled = true;
            }


            const success =
                await sendFeedback(
                    "yes"
                );


            if (success) {

                feedbackYes.textContent =
                    "👍 Thank you";

            } else {

                feedbackYes.disabled =
                    false;

                if (feedbackNo) {
                    feedbackNo.disabled =
                        false;
                }
            }

        }
    );
}


// ==========================================
// FEEDBACK - NO
// ==========================================

if (feedbackNo) {

    feedbackNo.addEventListener(
        "click",
        async function () {

            // Prevent multiple clicks
            if (feedbackYes) {
                feedbackYes.disabled =
                    true;
            }

            feedbackNo.disabled =
                true;


            const success =
                await sendFeedback(
                    "no"
                );


            if (success) {

                feedbackNo.textContent =
                    "👎 Thank you";

            } else {

                if (feedbackYes) {
                    feedbackYes.disabled =
                        false;
                }

                feedbackNo.disabled =
                    false;
            }

        }
    );
}


// ==========================================
// RESET FEEDBACK
// ==========================================

function resetFeedback() {

    if (feedbackYes) {

        feedbackYes.disabled =
            false;

        feedbackYes.textContent =
            "👍 Yes";
    }

    if (feedbackNo) {

        feedbackNo.disabled =
            false;

        feedbackNo.textContent =
            "👎 No";
    }
}


// ==========================================
// INITIAL STATE
// ==========================================

hideLoading();
hideError();
hideAnswer();
hideSources();
hideReviewMessage();
resetFeedback();


// ==========================================
// APPLICATION READY
// ==========================================

console.log(
    "ITNEXUS Knowledge Base frontend loaded successfully."
);

console.log(
    "API:",
    API_URL
);