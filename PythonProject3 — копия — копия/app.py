import os
from flask import Flask, render_template, request, jsonify
from data import DANCE_STYLES, DANCES, FIGURES

app = Flask(__name__)

# Конфигурация для продакшена
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-123')
app.config['DEBUG'] = os.environ.get('DEBUG', 'False').lower() == 'true'


@app.route('/')
def index():
    """Главная страница сайта"""
    return render_template('index.html',
                           dance_styles=DANCE_STYLES,
                           dances=DANCES)


@app.route('/figures')
def figures():
    """Страница со всеми фигурами"""
    dance_type = request.args.get('dance_type', 'all')

    filtered_figures = {}
    if dance_type == 'all':
        filtered_figures = FIGURES
    else:
        if dance_type in FIGURES:
            filtered_figures = {dance_type: FIGURES[dance_type]}

    return render_template('figures.html',
                           dances=DANCES,
                           figures=filtered_figures,
                           dance_type=dance_type)


@app.route('/dance/<dance_name>')
def dance_detail(dance_name):
    """Страница с детальной информацией о танце"""
    if dance_name not in DANCES:
        return "Танец не найден", 404

    dance = DANCES[dance_name]
    figures_list = FIGURES.get(dance_name, [])

    return render_template('dance_detail.html',
                           dance=dance,
                           dance_key=dance_name,
                           figures=figures_list)


@app.route('/figure/<dance_name>/<int:figure_index>')
def figure_detail(dance_name, figure_index):
    """Страница с детальной информацией о фигуре"""
    if dance_name not in DANCES:
        return "Танец не найден", 404

    dance = DANCES[dance_name]
    figures_list = FIGURES.get(dance_name, [])

    # Проверяем, существует ли фигура с таким индексом
    if figure_index < 0 or figure_index >= len(figures_list):
        return "Фигура не найдена", 404

    figure = figures_list[figure_index]

    # Проверяем, есть ли технические данные
    has_technical_data = 'technical_data' in figure

    return render_template('figure_detail.html',
                           dance=dance,
                           dance_key=dance_name,
                           figure=figure,
                           figure_index=figure_index,
                           total_figures=len(figures_list),
                           dance_style=dance['style'],
                           has_technical_data=has_technical_data)


@app.route('/api/figures')
def api_figures():
    """API endpoint для получения фигур"""
    dance_type = request.args.get('dance_type', 'all')

    if dance_type == 'all':
        return jsonify(FIGURES)
    elif dance_type in FIGURES:
        return jsonify({dance_type: FIGURES[dance_type]})
    else:
        return jsonify({'error': 'Dance type not found'}), 404


@app.errorhandler(404)
def page_not_found(e):
    """Обработка 404 ошибки"""
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    """Обработка 500 ошибки"""
    return render_template('500.html'), 500



if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port, debug=False)