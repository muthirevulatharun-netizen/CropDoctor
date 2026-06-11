/**
 * AgriVision AI - Dashboard Charts
 */

document.addEventListener('DOMContentLoaded', () => {
    initDiseaseChart();
    initCropChart();
});

function getChartColors() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    return {
        text: isDark ? '#e8eaed' : '#6b7280',
        grid: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)'
    };
}

const chartColors = [
    '#2d6a4f', '#40916c', '#52b788', '#74c69d', '#95d5b2',
    '#b7e4c7', '#d8f3dc', '#1b4332', '#081c15', '#f59e0b'
];

function initDiseaseChart() {
    const canvas = document.getElementById('diseaseChart');
    if (!canvas || typeof diseaseData === 'undefined' || !diseaseData.length) return;

    const colors = getChartColors();
    new Chart(canvas, {
        type: 'doughnut',
        data: {
            labels: diseaseData.map(d => d.disease_name),
            datasets: [{
                data: diseaseData.map(d => d.count),
                backgroundColor: chartColors.slice(0, diseaseData.length),
                borderWidth: 0,
                hoverOffset: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: colors.text, padding: 16, usePointStyle: true, font: { size: 11 } }
                }
            },
            cutout: '65%'
        }
    });
}

function initCropChart() {
    const canvas = document.getElementById('cropChart');
    if (!canvas || typeof cropData === 'undefined' || !cropData.length) return;

    const colors = getChartColors();
    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: cropData.map(c => c.crop_type),
            datasets: [{
                label: 'Scans',
                data: cropData.map(c => c.count),
                backgroundColor: 'rgba(45, 106, 79, 0.7)',
                borderColor: '#2d6a4f',
                borderWidth: 1,
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { color: colors.text, stepSize: 1 },
                    grid: { color: colors.grid }
                },
                x: {
                    ticks: { color: colors.text },
                    grid: { display: false }
                }
            }
        }
    });
}
