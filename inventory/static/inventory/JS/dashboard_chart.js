// Monthly IN/OUT bar chart on the dashboard.
// Data comes from the template via {{ chart_data|json_script:"chart-data" }}.
const chartDataEl = document.getElementById('chart-data');
const chartCanvas = document.getElementById('monthlyChart');

if (chartDataEl && chartCanvas) {
    const data = JSON.parse(chartDataEl.textContent);
    new Chart(chartCanvas, {
        type: 'bar',
        data: {
            labels: data.labels,
            datasets: [
                { label: 'IN', data: data.in_data, backgroundColor: '#1976d2', borderRadius: 6 },
                { label: 'OUT', data: data.out_data, backgroundColor: '#f59e0b', borderRadius: 6 },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true, ticks: { stepSize: 1 } },
            },
        },
    });
}
