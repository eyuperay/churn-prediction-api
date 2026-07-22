// ============================================================
// Churn Prediction Dashboard
// Frontend API Integration
// ============================================================

class ChurnDashboard {

    constructor() {
        this.apiBase = "http://localhost:8000";

        this.customers = [];
        this.currentFilter = "high";

        this.riskChart = null;
        this.predictionChart = null;

        this.init();
    }


    // ========================================================
    // INITIALIZE DASHBOARD
    // ========================================================

    async init() {

        this.setupEventListeners();

        await this.refreshDashboard();

        // Auto refresh every 30 seconds
        setInterval(() => {
            this.refreshDashboard();
        }, 30000);
    }


    // ========================================================
    // API HELPER
    // ========================================================

    async apiRequest(url, options = {}) {

        const response = await fetch(
            `${this.apiBase}${url}`,
            options
        );

        if (!response.ok) {

            let errorMessage =
                `API Error: ${response.status}`;

            try {

                const errorData =
                    await response.json();

                if (errorData.detail) {
                    errorMessage =
                        errorData.detail;
                }

            } catch (error) {
                // Ignore JSON parsing error
            }

            throw new Error(errorMessage);
        }

        return await response.json();
    }


    // ========================================================
    // REFRESH EVERYTHING
    // ========================================================

    async refreshDashboard() {

        try {

            this.showLoading();

            await Promise.all([
                this.loadStats(),
                this.loadCustomers()
            ]);

            this.renderCustomerTable();

            this.renderCharts();

            this.updateApiStatus(true);

        } catch (error) {

            console.error(
                "Dashboard refresh error:",
                error
            );

            this.updateApiStatus(false);

            this.showError(
                "Dashboard data could not be loaded."
            );
        }
    }


    // ========================================================
    // LOAD DASHBOARD STATS
    // ========================================================

    async loadStats() {

        const stats = await this.apiRequest(
            "/api/dashboard/stats"
        );

        this.renderStats(stats);

        return stats;
    }


    // ========================================================
    // RENDER STATS
    // ========================================================

    renderStats(stats) {

        const totalCustomers =
            document.getElementById(
                "totalCustomers"
            );

        const highRiskCount =
            document.getElementById(
                "highRiskCount"
            );

        const mediumRiskCount =
            document.getElementById(
                "mediumRiskCount"
            );

        const lowRiskCount =
            document.getElementById(
                "lowRiskCount"
            );

        const churnRate =
            document.getElementById(
                "churnRate"
            );

        const avgRiskScore =
            document.getElementById(
                "avgRiskScore"
            );

        const predictionsToday =
            document.getElementById(
                "predictionsToday"
            );


        if (totalCustomers) {

            totalCustomers.textContent =
                stats.total_customers ?? 0;
        }


        if (highRiskCount) {

            highRiskCount.textContent =
                stats.high_risk_customers ?? 0;
        }


        if (mediumRiskCount) {

            mediumRiskCount.textContent =
                stats.medium_risk_customers ?? 0;
        }


        if (lowRiskCount) {

            lowRiskCount.textContent =
                stats.low_risk_customers ?? 0;
        }


        if (churnRate) {

            churnRate.textContent =
                `${stats.churn_rate ?? 0}%`;
        }


        if (avgRiskScore) {

            avgRiskScore.textContent =
                `${stats.average_risk_score ?? 0}%`;
        }


        if (predictionsToday) {

            predictionsToday.textContent =
                stats.predictions_today ?? 0;
        }
    }


    // ========================================================
    // LOAD ALL CUSTOMERS
    // ========================================================

    async loadCustomers() {

        this.customers = await this.apiRequest(
            "/api/customers/?skip=0&limit=100"
        );

        return this.customers;
    }


    // ========================================================
    // FILTER CUSTOMERS
    // ========================================================

    getFilteredCustomers() {

        if (!this.customers) {
            return [];
        }


        switch (this.currentFilter) {

            case "all":

                return this.customers;


            case "high":

                return this.customers.filter(
                    customer =>
                        Number(
                            customer.churn_risk_score || 0
                        ) >= 70
                );


            case "medium":

                return this.customers.filter(
                    customer => {

                        const score =
                            Number(
                                customer.churn_risk_score || 0
                            );

                        return (
                            score >= 40 &&
                            score < 70
                        );
                    }
                );


            case "low":

                return this.customers.filter(
                    customer =>
                        Number(
                            customer.churn_risk_score || 0
                        ) < 40
                );


            default:

                return this.customers;
        }
    }


    // ========================================================
    // RENDER CUSTOMER TABLE
    // ========================================================

    renderCustomerTable() {

        const tbody =
            document.getElementById(
                "highRiskTableBody"
            );

        if (!tbody) {
            return;
        }


        const customers =
            this.getFilteredCustomers();


        // Update table title
        this.updateTableTitle();


        if (customers.length === 0) {

            tbody.innerHTML = `
                <tr>
                    <td
                        colspan="7"
                        style="
                            text-align:center;
                            padding:30px;
                            color:#888;
                        "
                    >
                        No customers found
                    </td>
                </tr>
            `;

            return;
        }


        tbody.innerHTML =
            customers
                .sort(
                    (
                        a,
                        b
                    ) =>
                        Number(
                            b.churn_risk_score || 0
                        ) -
                        Number(
                            a.churn_risk_score || 0
                        )
                )
                .map(
                    customer =>
                        this.createCustomerRow(
                            customer
                        )
                )
                .join("");
    }


    // ========================================================
    // CREATE CUSTOMER TABLE ROW
    // ========================================================

    createCustomerRow(customer) {

        const riskScore =
            Number(
                customer.churn_risk_score || 0
            );


        const riskClass =
            this.getRiskClass(
                riskScore
            );


        const prediction =
            customer.churn_prediction
                ? "Yes"
                : "No";


        return `
            <tr>

                <td>
                    <strong>
                        ${customer.customer_id}
                    </strong>
                </td>

                <td>
                    ${customer.tenure_months ?? 0}
                    months
                </td>

                <td>
                    $${Number(
            customer.total_spent || 0
        ).toFixed(2)}
                </td>

                <td>
                    ${customer.days_since_last_purchase ?? 0}
                    days
                </td>

                <td>
                    <span
                        class="risk-badge ${riskClass}"
                    >
                        ${riskScore.toFixed(2)}%
                    </span>
                </td>

                <td>
                    ${prediction}
                </td>

                <td>

                    <button
                        onclick="
                            dashboard.predictCustomer(
                                '${customer.customer_id}'
                            )
                        "
                        class="btn-primary"
                        style="
                            font-size:0.8rem;
                            padding:5px 12px;
                        "
                    >
                        Predict
                    </button>

                </td>

            </tr>
        `;
    }


    // ========================================================
    // RISK CLASS
    // ========================================================

    getRiskClass(score) {

        if (score >= 70) {
            return "high";
        }

        if (score >= 40) {
            return "medium";
        }

        return "low";
    }


    // ========================================================
    // UPDATE TABLE TITLE
    // ========================================================

    updateTableTitle() {

        const title =
            document.querySelector(
                ".table-container h3"
            );

        if (!title) {
            return;
        }


        const titles = {

            all:
                "👥 All Customers",

            high:
                "🔴 High Risk Customers",

            medium:
                "🟡 Medium Risk Customers",

            low:
                "🟢 Low Risk Customers"
        };


        title.textContent =
            titles[
            this.currentFilter
            ] || "Customers";
    }


    // ========================================================
    // FILTER BY RISK
    // ========================================================

    filterCustomers(
        filter
    ) {

        this.currentFilter =
            filter;

        this.renderCustomerTable();

        this.highlightActiveCard();
    }


    // ========================================================
    // HIGHLIGHT ACTIVE CARD
    // ========================================================

    highlightActiveCard() {

        const cards =
            document.querySelectorAll(
                ".stat-card"
            );


        cards.forEach(
            card =>
                card.classList.remove(
                    "active-filter"
                )
        );


        const filterIndex = {

            all: 0,

            high: 1,

            medium: 2,

            low: 3
        };


        const index =
            filterIndex[
            this.currentFilter
            ];


        if (
            index !== undefined &&
            cards[index]
        ) {

            cards[index]
                .classList.add(
                    "active-filter"
                );
        }
    }


    // ========================================================
    // RENDER CHARTS
    // ========================================================

    renderCharts() {

        this.renderRiskChart();

        this.renderPredictionChart();
    }


    // ========================================================
    // RISK DISTRIBUTION CHART
    // ========================================================

    renderRiskChart() {

        const canvas =
            document.getElementById(
                "riskChart"
            );

        if (!canvas) {
            return;
        }


        const high =
            this.customers.filter(
                customer =>
                    Number(
                        customer.churn_risk_score || 0
                    ) >= 70
            ).length;


        const medium =
            this.customers.filter(
                customer => {

                    const score =
                        Number(
                            customer.churn_risk_score || 0
                        );

                    return (
                        score >= 40 &&
                        score < 70
                    );
                }
            ).length;


        const low =
            this.customers.filter(
                customer =>
                    Number(
                        customer.churn_risk_score || 0
                    ) < 40
            ).length;


        if (this.riskChart) {

            this.riskChart.destroy();
        }


        this.riskChart =
            new Chart(
                canvas,
                {
                    type: "doughnut",

                    data: {

                        labels: [
                            "High Risk",
                            "Medium Risk",
                            "Low Risk"
                        ],

                        datasets: [
                            {
                                data: [
                                    high,
                                    medium,
                                    low
                                ]
                            }
                        ]
                    },

                    options: {

                        responsive: true,

                        plugins: {

                            legend: {
                                position:
                                    "bottom"
                            }
                        }
                    }
                }
            );
    }


    // ========================================================
    // PREDICTION CHART
    // ========================================================

    renderPredictionChart() {

        const canvas =
            document.getElementById(
                "predictionChart"
            );

        if (!canvas) {
            return;
        }


        const predictedChurn =
            this.customers.filter(
                customer =>
                    customer.churn_prediction === true
            ).length;


        const notPredictedChurn =
            this.customers.length -
            predictedChurn;


        if (this.predictionChart) {

            this.predictionChart.destroy();
        }


        this.predictionChart =
            new Chart(
                canvas,
                {
                    type: "doughnut",

                    data: {

                        labels: [
                            "Predicted Churn",
                            "Not Predicted"
                        ],

                        datasets: [
                            {
                                data: [
                                    predictedChurn,
                                    notPredictedChurn
                                ]
                            }
                        ]
                    },

                    options: {

                        responsive: true,

                        plugins: {

                            legend: {
                                position:
                                    "bottom"
                            }
                        }
                    }
                }
            );
    }


    // ========================================================
    // PREDICT SINGLE CUSTOMER
    // ========================================================

    async predictCustomer(
        customerId
    ) {

        try {

            const customer =
                this.customers.find(
                    item =>
                        item.customer_id ===
                        customerId
                );


            if (!customer) {

                alert(
                    "Customer data not found."
                );

                return;
            }


            const prediction =
                await this.apiRequest(
                    "/api/predict/",
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body:
                            JSON.stringify(
                                customer
                            )
                    }
                );


            alert(
                `Customer: ${prediction.customer_id}

Churn Probability: ${(
                    prediction.churn_probability *
                    100
                ).toFixed(2)}%

Risk Level: ${prediction.risk_level}

Churn Prediction: ${prediction.churn_prediction
                    ? "Yes"
                    : "No"
                }`
            );


            await this.refreshDashboard();

        } catch (error) {

            console.error(
                "Prediction error:",
                error
            );

            alert(
                `Prediction error: ${error.message}`
            );
        }
    }


    // ========================================================
    // PREDICT ALL CUSTOMERS
    // ========================================================

    async predictAll() {

        if (
            !confirm(
                "This will predict churn for all customers. Continue?"
            )
        ) {

            return;
        }


        try {

            const customers =
                await this.apiRequest(
                    "/api/customers/?skip=0&limit=100"
                );


            if (
                !customers ||
                customers.length === 0
            ) {

                alert(
                    "No customers found."
                );

                return;
            }


            const result =
                await this.apiRequest(
                    "/api/predict/batch",
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body:
                            JSON.stringify(
                                {
                                    customers:
                                        customers
                                }
                            )
                    }
                );


            const highRisk =
                result.filter(
                    item =>
                        item.churn_probability >=
                        0.7
                ).length;


            const mediumRisk =
                result.filter(
                    item =>
                        item.churn_probability >=
                        0.4 &&
                        item.churn_probability <
                        0.7
                ).length;


            const lowRisk =
                result.filter(
                    item =>
                        item.churn_probability <
                        0.4
                ).length;


            alert(
                `Batch prediction completed!

Processed: ${result.length}

High Risk: ${highRisk}

Medium Risk: ${mediumRisk}

Low Risk: ${lowRisk}`
            );


            await this.refreshDashboard();

        } catch (error) {

            console.error(
                "Batch prediction error:",
                error
            );

            alert(
                `Batch prediction error: ${error.message}`
            );
        }
    }


    // ========================================================
    // MODEL INFORMATION
    // ========================================================

    async showModelInfo() {

        try {

            const model =
                await this.apiRequest(
                    "/api/predict/model/info"
                );


            const featureList =
                model.features
                    ? model.features.join(
                        "\n"
                    )
                    : "No features available";


            alert(
                `Model Version: ${model.model_version
                }

Features:

${featureList}`
            );

        } catch (error) {

            console.error(
                "Model info error:",
                error
            );

            alert(
                `Model info error: ${error.message}`
            );
        }
    }


    // ========================================================
    // API STATUS
    // ========================================================

    updateApiStatus(
        online
    ) {

        const status =
            document.querySelector(
                ".status span:last-child"
            );


        const dot =
            document.querySelector(
                ".status-dot"
            );


        if (status) {

            status.textContent =
                online
                    ? "API Online"
                    : "API Offline";
        }


        if (dot) {

            dot.classList.toggle(
                "offline",
                !online
            );
        }
    }


    // ========================================================
    // LOADING
    // ========================================================

    showLoading() {

        const tbody =
            document.getElementById(
                "highRiskTableBody"
            );


        if (tbody) {

            tbody.innerHTML = `
                <tr>
                    <td
                        colspan="7"
                        style="
                            text-align:center;
                            padding:30px;
                        "
                    >
                        Loading customers...
                    </td>
                </tr>
            `;
        }
    }


    // ========================================================
    // ERROR
    // ========================================================

    showError(
        message
    ) {

        const tbody =
            document.getElementById(
                "highRiskTableBody"
            );


        if (tbody) {

            tbody.innerHTML = `
                <tr>
                    <td
                        colspan="7"
                        style="
                            text-align:center;
                            padding:30px;
                            color:#e53e3e;
                        "
                    >
                        ${message}
                    </td>
                </tr>
            `;
        }
    }


    // ========================================================
    // EVENT LISTENERS
    // ========================================================

    setupEventListeners() {

        // Export button is intentionally disabled
        // because backend has no report endpoint.


        // Stat cards

        const statCards =
            document.querySelectorAll(
                ".stat-card"
            );


        if (statCards[0]) {

            statCards[0]
                .addEventListener(
                    "click",
                    () =>
                        this.filterCustomers(
                            "all"
                        )
                );
        }


        if (statCards[1]) {

            statCards[1]
                .addEventListener(
                    "click",
                    () =>
                        this.filterCustomers(
                            "high"
                        )
                );
        }


        if (statCards[2]) {

            statCards[2]
                .addEventListener(
                    "click",
                    () =>
                        this.filterCustomers(
                            "medium"
                        )
                );
        }


        if (statCards[3]) {

            statCards[3]
                .addEventListener(
                    "click",
                    () =>
                        this.filterCustomers(
                            "low"
                        )
                );
        }


        // Refresh button

        const refreshButton =
            document.getElementById(
                "refreshCustomers"
            );


        if (refreshButton) {

            refreshButton
                .addEventListener(
                    "click",
                    () =>
                        this.refreshDashboard()
                );
        }


        // Predict All

        const predictAllButtons =
            document.querySelectorAll(
                "[data-action='predict-all']"
            );


        predictAllButtons.forEach(
            button => {

                button.addEventListener(
                    "click",
                    () =>
                        this.predictAll()
                );
            }
        );


        // Model Info

        const modelInfoButtons =
            document.querySelectorAll(
                "[data-action='model-info']"
            );


        modelInfoButtons.forEach(
            button => {

                button.addEventListener(
                    "click",
                    () =>
                        this.showModelInfo()
                );
            }
        );
    }
}


// ============================================================
// INITIALIZE DASHBOARD
// ============================================================

let dashboard;


document.addEventListener(
    "DOMContentLoaded",
    () => {

        dashboard =
            new ChurnDashboard();
    }
);