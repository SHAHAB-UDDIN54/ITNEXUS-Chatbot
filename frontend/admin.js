// ==========================================
// INTEXUS - ADMIN DASHBOARD
// ==========================================


// ==========================================
// API CONFIGURATION
// ==========================================

const API_URL = "http://127.0.0.1:8000";


// ==========================================
// API ENDPOINTS
// ==========================================

const API_ENDPOINTS = {

    stats:
        `${API_URL}/api/admin/stats`,

    feedback:
        `${API_URL}/api/admin/feedback`,

    reviews:
        `${API_URL}/api/admin/reviews`,

    reviewAnswer:
        (id) =>
            `${API_URL}/api/admin/reviews/${id}`

};


// ==========================================
// DOM ELEMENTS
// ==========================================

const elements = {

    // Statistics

    totalFeedback:
        document.getElementById("totalFeedback"),

    positiveFeedback:
        document.getElementById("positiveFeedback"),

    negativeFeedback:
        document.getElementById("negativeFeedback"),

    pendingReviews:
        document.getElementById("pendingReviews"),

    reviewedQuestions:
        document.getElementById("reviewedQuestions"),


    // Counts

    feedbackCount:
        document.getElementById("feedbackCount"),

    reviewCount:
        document.getElementById("reviewCount"),


    // Tables

    feedbackTableBody:
        document.getElementById("feedbackTableBody"),

    reviewsTableBody:
        document.getElementById("reviewsTableBody"),


    // Empty states

    feedbackEmpty:
        document.getElementById("feedbackEmpty"),

    reviewsEmpty:
        document.getElementById("reviewsEmpty"),


    // Loading / Error

    loadingMessage:
        document.getElementById("loadingMessage"),

    errorMessage:
        document.getElementById("errorMessage"),

    errorText:
        document.getElementById("errorText"),


    // Refresh

    refreshButton:
        document.getElementById("refreshButton"),


    // API Status

    apiStatus:
        document.getElementById("apiStatus"),


    // Navigation

    dashboardNav:
        document.getElementById("dashboardNav"),

    feedbackNav:
        document.getElementById("feedbackNav"),

    reviewsNav:
        document.getElementById("reviewsNav"),


    // Sections

    dashboardSection:
        document.getElementById("dashboardSection"),

    feedbackSection:
        document.getElementById("feedbackSection"),

    reviewsSection:
        document.getElementById("reviewsSection")

};


// ==========================================
// PAGE INITIALIZATION
// ==========================================

document.addEventListener(
    "DOMContentLoaded",
    () => {

        console.log(
            "ITNEXUS Admin Dashboard starting..."
        );

        loadDashboard();

        setupNavigation();

        setupRefreshButton();

    }
);


// ==========================================
// LOAD COMPLETE DASHBOARD
// ==========================================

async function loadDashboard() {

    showLoading();

    hideError();

    setRefreshButtonLoading(true);

    try {

        console.log(
            "Loading admin dashboard data..."
        );


        const [
            stats,
            feedbackData,
            reviewData
        ] = await Promise.all([

            fetchJSON(
                API_ENDPOINTS.stats
            ),

            fetchJSON(
                API_ENDPOINTS.feedback
            ),

            fetchJSON(
                API_ENDPOINTS.reviews
            )

        ]);


        console.log(
            "Stats:",
            stats
        );

        console.log(
            "Feedback:",
            feedbackData
        );

        console.log(
            "Reviews:",
            reviewData
        );


        // Update dashboard

        updateStats(
            stats
        );

        updateFeedbackTable(
            feedbackData
        );

        updateReviewsTable(
            reviewData
        );


        // API connected

        setAPIStatus(
            true
        );


        console.log(
            "ITNEXUS Admin Dashboard loaded successfully."
        );

    }

    catch (error) {

        console.error(
            "Admin Dashboard Error:",
            error
        );


        setAPIStatus(
            false
        );


        showError(
            getErrorMessage(error)
        );

    }

    finally {

        hideLoading();

        setRefreshButtonLoading(
            false
        );

    }

}


// ==========================================
// FETCH JSON FROM API
// ==========================================

async function fetchJSON(url) {

    let response;


    try {

        response = await fetch(
            url
        );

    }

    catch (error) {

        throw new Error(
            "FastAPI server se connection nahi ho saka."
        );

    }


    let data;


    try {

        data =
            await response.json();

    }

    catch (error) {

        throw new Error(
            "Server ne valid JSON response nahi diya."
        );

    }


    if (!response.ok) {

        throw new Error(

            data.detail ||

            data.message ||

            `API Error: ${response.status}`

        );

    }


    return data;

}


// ==========================================
// UPDATE STATISTICS
// ==========================================

function updateStats(stats) {

    elements.totalFeedback.textContent =
        formatNumber(
            stats?.total_feedback
        );


    elements.positiveFeedback.textContent =
        formatNumber(
            stats?.positive_feedback
        );


    elements.negativeFeedback.textContent =
        formatNumber(
            stats?.negative_feedback
        );


    elements.pendingReviews.textContent =
        formatNumber(
            stats?.pending_reviews
        );


    elements.reviewedQuestions.textContent =
        formatNumber(
            stats?.reviewed_questions
        );

}


// ==========================================
// UPDATE FEEDBACK TABLE
// ==========================================

function updateFeedbackTable(data) {

    elements.feedbackTableBody.innerHTML =
        "";


    const feedback =
        Array.isArray(
            data?.feedback
        )
            ? data.feedback
            : [];


    // Count

    elements.feedbackCount.textContent =
        `${feedback.length} record${
            feedback.length === 1
                ? ""
                : "s"
        }`;


    // Empty state

    if (
        feedback.length === 0
    ) {

        elements.feedbackEmpty.classList.remove(
            "hidden"
        );

        return;

    }


    elements.feedbackEmpty.classList.add(
        "hidden"
    );


    // Create rows

    feedback.forEach(
        item => {

            const row =
                document.createElement(
                    "tr"
                );


            // ----------------------------------
            // ID
            // ----------------------------------

            const idCell =
                document.createElement(
                    "td"
                );

            idCell.textContent =
                item.id ?? "-";


            // ----------------------------------
            // QUESTION
            // ----------------------------------

            const questionCell =
                document.createElement(
                    "td"
                );

            questionCell.className =
                "question-cell";

            questionCell.textContent =
                item.question || "-";


            // ----------------------------------
            // ANSWER
            // ----------------------------------

            const answerCell =
                document.createElement(
                    "td"
                );

            answerCell.className =
                "answer-cell";

            answerCell.textContent =
                item.answer || "-";


            // ----------------------------------
            // FEEDBACK
            // ----------------------------------

            const feedbackCell =
                document.createElement(
                    "td"
                );


            const feedbackBadge =
                document.createElement(
                    "span"
                );


            feedbackBadge.className =
                "feedback-badge";


            const feedback =
                String(
                    item.feedback || ""
                ).toLowerCase();


            if (
                feedback === "yes"
            ) {

                feedbackBadge.classList.add(
                    "feedback-yes"
                );

                feedbackBadge.textContent =
                    "👍 Yes";

            }

            else {

                feedbackBadge.classList.add(
                    "feedback-no"
                );

                feedbackBadge.textContent =
                    "👎 No";

            }


            feedbackCell.appendChild(
                feedbackBadge
            );


            // ----------------------------------
            // DATE
            // ----------------------------------

            const dateCell =
                document.createElement(
                    "td"
                );

            dateCell.textContent =
                formatDate(
                    item.created_at
                );


            // ----------------------------------
            // ADD CELLS
            // ----------------------------------

            row.appendChild(
                idCell
            );

            row.appendChild(
                questionCell
            );

            row.appendChild(
                answerCell
            );

            row.appendChild(
                feedbackCell
            );

            row.appendChild(
                dateCell
            );


            elements.feedbackTableBody.appendChild(
                row
            );

        }
    );

}


// ==========================================
// UPDATE REVIEW QUESTIONS TABLE
// ==========================================

function updateReviewsTable(data) {

    elements.reviewsTableBody.innerHTML =
        "";


    const reviews =
        Array.isArray(
            data?.reviews
        )
            ? data.reviews
            : [];


    // Count

    elements.reviewCount.textContent =
        `${reviews.length} record${
            reviews.length === 1
                ? ""
                : "s"
        }`;


    // Empty state

    if (
        reviews.length === 0
    ) {

        elements.reviewsEmpty.classList.remove(
            "hidden"
        );

        return;

    }


    elements.reviewsEmpty.classList.add(
        "hidden"
    );


    // Create rows

    reviews.forEach(
        item => {

            const row =
                document.createElement(
                    "tr"
                );


            // ----------------------------------
            // ID
            // ----------------------------------

            const idCell =
                document.createElement(
                    "td"
                );

            idCell.textContent =
                item.id ?? "-";


            // ----------------------------------
            // QUESTION
            // ----------------------------------

            const questionCell =
                document.createElement(
                    "td"
                );

            questionCell.className =
                "question-cell";

            questionCell.textContent =
                item.question || "-";


            // ----------------------------------
            // ANSWER
            // ----------------------------------

            const answerCell =
                document.createElement(
                    "td"
                );

            answerCell.className =
                "answer-cell";

            answerCell.textContent =
                item.answer || "-";


            // ----------------------------------
            // STATUS
            // ----------------------------------

            const statusCell =
                document.createElement(
                    "td"
                );


            const statusBadge =
                document.createElement(
                    "span"
                );


            statusBadge.className =
                "status-badge";


            const status =
                String(
                    item.status || "pending"
                ).toLowerCase();


            if (
                status === "reviewed"
            ) {

                statusBadge.classList.add(
                    "status-reviewed"
                );

                statusBadge.textContent =
                    "✓ Reviewed";

            }

            else {

                statusBadge.classList.add(
                    "status-pending"
                );

                statusBadge.textContent =
                    "Pending";

            }


            statusCell.appendChild(
                statusBadge
            );


            // ----------------------------------
            // CREATED DATE
            // ----------------------------------

            const createdCell =
                document.createElement(
                    "td"
                );

            createdCell.textContent =
                formatDate(
                    item.created_at
                );


            // ----------------------------------
            // REVIEWED DATE
            // ----------------------------------

            const reviewedCell =
                document.createElement(
                    "td"
                );

            reviewedCell.textContent =
                item.reviewed_at
                    ? formatDate(
                        item.reviewed_at
                    )
                    : "—";


            // ----------------------------------
            // ACTION
            // ----------------------------------

            const actionCell =
                document.createElement(
                    "td"
                );

            actionCell.className =
                "action-cell";


            if (
                status === "reviewed"
            ) {

                actionCell.textContent =
                    "✓ Answered";

            }

            else {

                actionCell.appendChild(
                    buildAnswerForm(
                        item
                    )
                );

            }


            // ----------------------------------
            // ADD CELLS
            // ----------------------------------

            row.appendChild(
                idCell
            );

            row.appendChild(
                questionCell
            );

            row.appendChild(
                answerCell
            );

            row.appendChild(
                statusCell
            );

            row.appendChild(
                createdCell
            );

            row.appendChild(
                reviewedCell
            );

            row.appendChild(
                actionCell
            );


            elements.reviewsTableBody.appendChild(
                row
            );

        }
    );

}


// ==========================================
// BUILD ANSWER FORM
// ==========================================

function buildAnswerForm(item) {

    const wrapper =
        document.createElement(
            "div"
        );

    wrapper.className =
        "answer-form";


    // ----------------------------------
    // TEXTAREA
    // ----------------------------------

    const textarea =
        document.createElement(
            "textarea"
        );

    textarea.className =
        "answer-textarea";

    textarea.placeholder =
        "Type the answer to save & teach the chatbot...";

    textarea.rows = 3;


    // ----------------------------------
    // SUBMIT BUTTON
    // ----------------------------------

    const submitButton =
        document.createElement(
            "button"
        );

    submitButton.type =
        "button";

    submitButton.className =
        "answer-submit-button";

    submitButton.textContent =
        "Save Answer";


    // ----------------------------------
    // STATUS TEXT
    // ----------------------------------

    const statusText =
        document.createElement(
            "span"
        );

    statusText.className =
        "answer-form-status";


    // ----------------------------------
    // CLICK EVENT
    // ----------------------------------

    submitButton.addEventListener(
        "click",
        async () => {

            const answerText =
                textarea.value.trim();


            // Validate

            if (!answerText) {

                statusText.textContent =
                    "Please type an answer first.";

                statusText.className =
                    "answer-form-status answer-form-error";

                textarea.focus();

                return;

            }


            // Loading state

            submitButton.disabled =
                true;

            submitButton.textContent =
                "Saving...";

            statusText.textContent =
                "";

            statusText.className =
                "answer-form-status";


            try {

                const response =
                    await fetch(
                        API_ENDPOINTS.reviewAnswer(
                            item.id
                        ),
                        {
                            method: "PUT",

                            headers: {
                                "Content-Type":
                                    "application/json"
                            },

                            body:
                                JSON.stringify({
                                    answer:
                                        answerText
                                })
                        }
                    );


                let data = {};


                try {

                    data =
                        await response.json();

                }

                catch (error) {

                    data = {};

                }


                if (!response.ok) {

                    throw new Error(

                        data.detail ||

                        data.message ||

                        `API Error: ${response.status}`

                    );

                }


                // Success

                if (
                    data.added_to_knowledge_base
                ) {

                    statusText.textContent =
                        "Saved. Chatbot can now use this answer.";

                }

                else {

                    statusText.textContent =
                        "Answer saved, but it was not added to the knowledge base.";

                }


                statusText.className =
                    "answer-form-status answer-form-success";


                // Reload dashboard

                await loadDashboard();

            }

            catch (error) {

                console.error(
                    "Answer submission error:",
                    error
                );


                statusText.textContent =
                    getErrorMessage(
                        error
                    );

                statusText.className =
                    "answer-form-status answer-form-error";


                submitButton.disabled =
                    false;

                submitButton.textContent =
                    "Save Answer";

            }

        }
    );


    // ----------------------------------
    // APPEND ELEMENTS
    // ----------------------------------

    wrapper.appendChild(
        textarea
    );

    wrapper.appendChild(
        submitButton
    );

    wrapper.appendChild(
        statusText
    );


    return wrapper;

}


// ==========================================
// FORMAT DATE
// ==========================================

function formatDate(value) {

    if (!value) {

        return "—";

    }


    const date =
        new Date(value);


    if (
        Number.isNaN(
            date.getTime()
        )
    ) {

        return String(
            value
        );

    }


    return date.toLocaleString(
        "en-PK",
        {
            year: "numeric",
            month: "short",
            day: "numeric",
            hour: "2-digit",
            minute: "2-digit"
        }
    );

}


// ==========================================
// FORMAT NUMBER
// ==========================================

function formatNumber(value) {

    const number =
        Number(value);


    if (
        !Number.isFinite(number)
    ) {

        return "0";

    }


    return number.toLocaleString(
        "en-US"
    );

}


// ==========================================
// SHOW LOADING
// ==========================================

function showLoading() {

    elements.loadingMessage.classList.remove(
        "hidden"
    );

}


// ==========================================
// HIDE LOADING
// ==========================================

function hideLoading() {

    elements.loadingMessage.classList.add(
        "hidden"
    );

}


// ==========================================
// SHOW ERROR
// ==========================================

function showError(message) {

    elements.errorText.textContent =
        message;

    elements.errorMessage.classList.remove(
        "hidden"
    );

}


// ==========================================
// HIDE ERROR
// ==========================================

function hideError() {

    elements.errorText.textContent =
        "";

    elements.errorMessage.classList.add(
        "hidden"
    );

}


// ==========================================
// REFRESH BUTTON
// ==========================================

function setupRefreshButton() {

    if (
        !elements.refreshButton
    ) {

        return;

    }


    elements.refreshButton.addEventListener(
        "click",
        loadDashboard
    );

}


// ==========================================
// REFRESH BUTTON LOADING
// ==========================================

function setRefreshButtonLoading(
    isLoading
) {

    if (
        !elements.refreshButton
    ) {

        return;

    }


    elements.refreshButton.disabled =
        isLoading;


    elements.refreshButton.textContent =
        isLoading
            ? "↻ Loading..."
            : "↻ Refresh";

}


// ==========================================
// API STATUS
// ==========================================

function setAPIStatus(
    online
) {

    if (
        !elements.apiStatus
    ) {

        return;

    }


    if (online) {

        elements.apiStatus.textContent =
            "Online";

        elements.apiStatus.className =
            "api-online";

    }

    else {

        elements.apiStatus.textContent =
            "Offline";

        elements.apiStatus.className =
            "api-offline";

    }

}


// ==========================================
// ERROR MESSAGE
// ==========================================

function getErrorMessage(error) {

    if (!error) {

        return (
            "Dashboard data load nahi ho saka."
        );

    }


    const message =
        String(
            error.message || ""
        );


    if (

        message.includes(
            "connection nahi ho saka"
        )

        ||

        message.includes(
            "Failed to fetch"
        )

    ) {

        return (
            "FastAPI server se connection nahi ho saka. " +
            "Please make sure http://127.0.0.1:8000 running hai."
        );

    }


    return (
        message ||
        "Dashboard data load nahi ho saka."
    );

}


// ==========================================
// SIDEBAR NAVIGATION
// ==========================================

function setupNavigation() {


    // Dashboard

    if (
        elements.dashboardNav
    ) {

        elements.dashboardNav.addEventListener(
            "click",
            () => {

                activateNav(
                    elements.dashboardNav
                );


                window.scrollTo(
                    {
                        top: 0,
                        behavior: "smooth"
                    }
                );

            }
        );

    }


    // Feedback

    if (
        elements.feedbackNav
    ) {

        elements.feedbackNav.addEventListener(
            "click",
            () => {

                activateNav(
                    elements.feedbackNav
                );


                scrollToSection(
                    elements.feedbackSection
                );

            }
        );

    }


    // Reviews

    if (
        elements.reviewsNav
    ) {

        elements.reviewsNav.addEventListener(
            "click",
            () => {

                activateNav(
                    elements.reviewsNav
                );


                scrollToSection(
                    elements.reviewsSection
                );

            }
        );

    }

}


// ==========================================
// ACTIVATE NAVIGATION BUTTON
// ==========================================

function activateNav(
    activeButton
) {

    const buttons = [

        elements.dashboardNav,

        elements.feedbackNav,

        elements.reviewsNav

    ];


    buttons.forEach(
        button => {

            if (button) {

                button.classList.remove(
                    "active"
                );

            }

        }
    );


    if (
        activeButton
    ) {

        activeButton.classList.add(
            "active"
        );

    }

}


// ==========================================
// SCROLL TO SECTION
// ==========================================

function scrollToSection(
    section
) {

    if (!section) {

        return;

    }


    section.scrollIntoView(
        {
            behavior: "smooth",
            block: "start"
        }
    );

}


// ==========================================
// CONSOLE INFORMATION
// ==========================================

console.log(
    "ITNEXUS Admin Dashboard JavaScript loaded."
);

console.log(
    "API:",
    API_URL
);