let chartPagesInstance = null;
let chartCategoryInstance = null;
let chartProgressInstance = null;

document.addEventListener('DOMContentLoaded', () => {
    initChartModeTabs();
    loadStatisticsPage();
});

function initChartModeTabs() {
    const tabBtns = document.querySelectorAll('.chart-tab-btn');
    const mplSection = document.getElementById('matplotlibChartsSection');
    const chartjsSection = document.getElementById('chartjsChartsSection');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const mode = btn.dataset.chartMode;
            if (mode === 'matplotlib') {
                if (mplSection) mplSection.style.display = 'grid';
                if (chartjsSection) chartjsSection.style.display = 'none';
            } else {
                if (mplSection) mplSection.style.display = 'none';
                if (chartjsSection) chartjsSection.style.display = 'grid';
            }
        });
    });
}

async function loadStatisticsPage() {
    const currentUser = StorageService.getCurrentUser();
    if (!currentUser) return;

    const [data, mplData] = await Promise.all([
        StorageService.getStatistics(),
        StorageService.getMatplotlibCharts()
    ]);

    if (data && data.success) {
        const summary = data.summary || {};
        const charts = data.charts || {};

        document.getElementById('statTotalPages').textContent = (summary.totalPagesRead || 0).toLocaleString('vi-VN');
        document.getElementById('statAvgPages').textContent = (summary.avgPagesPerDay || 0).toLocaleString('vi-VN');
        document.getElementById('statReadingDays').textContent = summary.uniqueReadingDays || 0;
        document.getElementById('statCompletionRate').textContent = `${summary.completionRate || 0}%`;

        renderPagesByDayChart(charts.pagesByDate || {});
        renderCategoryChart(charts.categories || {});
        renderBookProgressChart(charts.bookProgress || []);
    }

    if (mplData && mplData.success && mplData.images) {
        const img1 = document.getElementById('mplPagesByDayImg');
        const img2 = document.getElementById('mplCategoriesImg');
        const img3 = document.getElementById('mplBookProgressImg');
        if (img1 && mplData.images.pagesByDay) img1.src = mplData.images.pagesByDay;
        if (img2 && mplData.images.categories) img2.src = mplData.images.categories;
        if (img3 && mplData.images.bookProgress) img3.src = mplData.images.bookProgress;
    }
}

function renderPagesByDayChart(pagesByDate) {
    const canvas = document.getElementById('chartPagesByDay');
    if (!canvas) return;

    if (chartPagesInstance) chartPagesInstance.destroy();

    const sortedDates = Object.keys(pagesByDate).sort();

    if (sortedDates.length === 0) {
        showChartEmptyState('chartPagesByDayContainer', 'Chưa có dữ liệu ngày đọc');
        return;
    }

    const labels = sortedDates.map(d => {
        const parts = d.split('-');
        return `${parts[2]}/${parts[1]}`;
    });
    const values = sortedDates.map(d => pagesByDate[d]);

    const ctx = canvas.getContext('2d');
    chartPagesInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Số trang đã đọc',
                data: values,
                backgroundColor: 'rgba(79, 70, 229, 0.85)',
                borderColor: '#4338ca',
                borderWidth: 1,
                borderRadius: 6,
                maxBarThickness: 40
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        title: (items) => `Ngày ${items[0].label}`,
                        label: (ctx) => `Số trang: ${ctx.parsed.y} trang`
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { stepSize: 10, color: '#64748b' },
                    grid: { color: '#f1f5f9' }
                },
                x: {
                    ticks: { color: '#64748b' },
                    grid: { display: false }
                }
            }
        }
    });
}

function renderCategoryChart(categoryCount) {
    const canvas = document.getElementById('chartBooksByCategory');
    if (!canvas) return;

    if (chartCategoryInstance) chartCategoryInstance.destroy();

    const labels = Object.keys(categoryCount);
    const data = Object.values(categoryCount);

    if (labels.length === 0) {
        showChartEmptyState('chartCategoryContainer', 'Chưa có sách trong tủ');
        return;
    }

    const totalBooks = data.reduce((a, b) => a + b, 0);
    const modernPalette = [
        '#4f46e5', '#06b6d4', '#10b981', '#f59e0b', '#ec4899',
        '#8b5cf6', '#14b8a6', '#f97316', '#6366f1', '#64748b'
    ];

    const ctx = canvas.getContext('2d');
    chartCategoryInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: modernPalette.slice(0, labels.length),
                borderWidth: 2,
                borderColor: '#ffffff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        boxWidth: 14,
                        padding: 12,
                        font: { family: 'Plus Jakarta Sans', size: 12 }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: (ctx) => ` ${ctx.label}: ${ctx.raw} cuốn (${Math.round((ctx.raw / totalBooks) * 100)}%)`
                    }
                }
            },
            cutout: '65%'
        }
    });
}

function renderBookProgressChart(bookProgressList) {
    const canvas = document.getElementById('chartBookProgress');
    if (!canvas) return;

    if (chartProgressInstance) chartProgressInstance.destroy();

    if (!bookProgressList || bookProgressList.length === 0) {
        showChartEmptyState('chartProgressContainer', 'Chưa có sách để hiển thị tiến độ');
        return;
    }

    const labels = bookProgressList.map(b => b.title.length > 25 ? b.title.substring(0, 25) + '...' : b.title);
    const percentages = bookProgressList.map(b => b.percent);
    const backgroundColors = bookProgressList.map(b => b.percent === 100 ? '#10b981' : '#4f46e5');

    const ctx = canvas.getContext('2d');
    chartProgressInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                axis: 'y',
                label: 'Tiến độ hoàn thành (%)',
                data: percentages,
                backgroundColor: backgroundColors,
                borderRadius: 6,
                maxBarThickness: 24
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (ctx) => {
                            const book = bookProgressList[ctx.dataIndex];
                            return `Đã đọc: ${book.readPages}/${book.totalPages} trang (${ctx.raw}%)`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: (val) => val + '%',
                        color: '#64748b'
                    },
                    grid: { color: '#f1f5f9' }
                },
                y: {
                    ticks: { color: '#0f172a', font: { weight: 600 } },
                    grid: { display: false }
                }
            }
        }
    });
}

function showChartEmptyState(containerId, message) {
    const container = document.getElementById(containerId);
    if (!container) return;
    container.innerHTML = `
        <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100%; color: var(--text-muted); font-size: 0.9rem;">
            <i class="fas fa-chart-pie" style="font-size: 2rem; margin-bottom: 0.5rem; opacity: 0.4;"></i>
            <span>${message}</span>
        </div>
    `;
}
