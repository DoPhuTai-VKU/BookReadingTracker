import io
import base64
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def _fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=120, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    buf.seek(0)
    encoded = base64.b64encode(buf.read()).decode('utf-8')
    return f"data:image/png;base64,{encoded}"


def _empty_chart_base64(message):
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.text(0.5, 0.5, message, ha='center', va='center', fontsize=12, color='#64748b')
    ax.axis('off')
    return _fig_to_base64(fig)


def compute_statistics_with_pandas(books, logs):
    books_rows = [
        {
            'id': b.id,
            'title': b.title,
            'category': b.category or 'Khác',
            'total_pages': b.total_pages,
            'read_pages': b.get_progress()['readPages'],
            'percent': b.get_progress()['percent'],
            'status': b.get_progress()['status']
        }
        for b in books
    ]

    logs_rows = [
        {
            'id': l.id,
            'book_id': l.book_id,
            'reading_date': l.reading_date,
            'pages_read': l.pages_read
        }
        for l in logs
    ]

    df_books = pd.DataFrame(books_rows)
    df_logs = pd.DataFrame(logs_rows)

    if not df_logs.empty:
        daily_series = df_logs.groupby('reading_date')['pages_read'].sum().sort_index()
        pages_arr = daily_series.to_numpy(dtype=float)
        total_pages_read = int(np.sum(pages_arr))
        unique_days = int(len(daily_series))
        avg_pages = int(np.round(np.mean(pages_arr)))
        max_pages_day = int(np.max(pages_arr))
        pages_by_date = {str(k): int(v) for k, v in daily_series.items()}
    else:
        total_pages_read = 0
        unique_days = 0
        avg_pages = 0
        max_pages_day = 0
        pages_by_date = {}

    if not df_books.empty:
        completed_count = int((df_books['status'] == 'Đã hoàn thành').sum())
        completion_rate = int(np.round((completed_count / len(df_books)) * 100))
        cat_counts = df_books['category'].value_counts()
        categories = {str(k): int(v) for k, v in cat_counts.items()}
        book_progress = [
            {
                'id': int(row['id']),
                'title': str(row['title']),
                'percent': int(row['percent']),
                'readPages': int(row['read_pages']),
                'totalPages': int(row['total_pages'])
            }
            for _, row in df_books.iterrows()
        ]
    else:
        completion_rate = 0
        categories = {}
        book_progress = []

    return {
        'summary': {
            'totalPagesRead': total_pages_read,
            'avgPagesPerDay': avg_pages,
            'maxPagesPerDay': max_pages_day,
            'uniqueReadingDays': unique_days,
            'completionRate': completion_rate
        },
        'charts': {
            'pagesByDate': pages_by_date,
            'categories': categories,
            'bookProgress': book_progress
        }
    }


def generate_matplotlib_charts(books, logs):
    stats = compute_statistics_with_pandas(books, logs)
    charts_data = stats['charts']

    plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'sans-serif']
    plt.rcParams['axes.edgecolor'] = '#e2e8f0'
    plt.rcParams['axes.linewidth'] = 0.8

    pages_by_date = charts_data['pagesByDate']
    if pages_by_date:
        dates = sorted(pages_by_date.keys())
        labels = [f"{d.split('-')[2]}/{d.split('-')[1]}" for d in dates]
        values = np.array([pages_by_date[d] for d in dates])

        fig, ax = plt.subplots(figsize=(6.5, 3.8))
        bars = ax.bar(labels, values, color='#4f46e5', width=0.55, edgecolor='#4338ca', zorder=3)
        ax.grid(axis='y', linestyle='--', alpha=0.5, color='#cbd5e1', zorder=0)
        ax.set_ylabel('Số trang', fontsize=10, color='#334155', fontweight='bold')
        ax.set_xlabel('Ngày đọc', fontsize=10, color='#334155', fontweight='bold')
        ax.set_title('Số trang đã đọc theo ngày', fontsize=12, fontweight='bold', color='#0f172a', pad=12)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        for bar in bars:
            h = bar.get_height()
            ax.annotate(f'{int(h)}', xy=(bar.get_x() + bar.get_width() / 2, h),
                        xytext=(0, 3), textcoords='offset points', ha='center', va='bottom', fontsize=8.5, color='#1e293b')
        if len(labels) > 8:
            plt.xticks(rotation=30, ha='right')
        pages_chart_b64 = _fig_to_base64(fig)
    else:
        pages_chart_b64 = _empty_chart_base64('Chưa có dữ liệu ngày đọc')

    categories = charts_data['categories']
    if categories:
        cat_labels = list(categories.keys())
        cat_values = np.array(list(categories.values()))
        palette = ['#4f46e5', '#06b6d4', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6', '#14b8a6', '#f97316']

        fig, ax = plt.subplots(figsize=(6.2, 3.8))
        wedges, texts, autotexts = ax.pie(
            cat_values,
            labels=None,
            autopct=lambda p: f'{p:.0f}%' if p >= 5 else '',
            startangle=90,
            colors=palette[:len(cat_labels)],
            wedgeprops={'width': 0.42, 'edgecolor': 'white', 'linewidth': 2},
            pctdistance=0.78
        )
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(9)
            autotext.set_fontweight('bold')
        ax.legend(wedges, [f"{lbl} ({val})" for lbl, val in zip(cat_labels, cat_values)],
                  loc='center left', bbox_to_anchor=(0.92, 0.5), frameon=False, fontsize=9)
        ax.set_title('Tỷ lệ sách theo thể loại', fontsize=12, fontweight='bold', color='#0f172a', pad=12)
        category_chart_b64 = _fig_to_base64(fig)
    else:
        category_chart_b64 = _empty_chart_base64('Chưa có sách trong tủ')

    book_progress = charts_data['bookProgress']
    if book_progress:
        titles = [b['title'][:28] + '...' if len(b['title']) > 28 else b['title'] for b in book_progress]
        percents = np.array([b['percent'] for b in book_progress])
        colors = ['#10b981' if p == 100 else '#4f46e5' for p in percents]

        fig_height = max(3.5, len(titles) * 0.65 + 1.0)
        fig, ax = plt.subplots(figsize=(10, fig_height))
        y_pos = np.arange(len(titles))
        bars = ax.barh(y_pos, percents, color=colors, height=0.55, zorder=3)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(titles, fontsize=9.5, color='#0f172a', fontweight='bold')
        ax.invert_yaxis()
        ax.set_xlim(0, 110)
        ax.grid(axis='x', linestyle='--', alpha=0.5, color='#cbd5e1', zorder=0)
        ax.set_xlabel('Tiến độ hoàn thành (%)', fontsize=10, color='#334155', fontweight='bold')
        ax.set_title('Tiến độ hoàn thành từng cuốn sách (%)', fontsize=12, fontweight='bold', color='#0f172a', pad=12)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        for bar, b in zip(bars, book_progress):
            w = bar.get_width()
            ax.annotate(f"{b['percent']}% ({b['readPages']}/{b['totalPages']})",
                        xy=(w, bar.get_y() + bar.get_height() / 2),
                        xytext=(5, 0), textcoords='offset points', ha='left', va='center', fontsize=8.5, color='#334155')
        progress_chart_b64 = _fig_to_base64(fig)
    else:
        progress_chart_b64 = _empty_chart_base64('Chưa có sách để hiển thị tiến độ')

    return {
        'pagesByDay': pages_chart_b64,
        'categories': category_chart_b64,
        'bookProgress': progress_chart_b64
    }
