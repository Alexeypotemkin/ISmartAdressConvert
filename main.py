from flask import Flask, render_template_string, request, jsonify
import re

app = Flask(__name__)

# HTML шаблон страницы
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Преобразователь адресов ISmart</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 10px;
            font-weight: bold;
            color: #555;
        }
        input {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 14px;
            box-sizing: border-box;
            margin-bottom: 15px;
        }
        button {
            background-color: #007bff;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            margin-bottom: 20px;
        }
        button:hover {
            background-color: #0056b3;
        }
        .result {
            margin-top: 20px;
            padding: 15px;
            background-color: #e9ecef;
            border-radius: 5px;
            border-left: 4px solid #007bff;
        }
        .result-label {
            font-weight: bold;
            margin-bottom: 10px;
            color: #333;
        }
        .url-container {
            margin: 10px 0;
            padding: 10px;
            background-color: white;
            border-radius: 5px;
            word-break: break-all;
        }
        .url-container a {
            color: #007bff;
            text-decoration: none;
            font-family: monospace;
            font-size: 14px;
        }
        .url-container a:hover {
            text-decoration: underline;
        }
        .copy-button {
            background-color: #28a745;
            color: white;
            padding: 8px 15px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
            margin-top: 10px;
        }
        .copy-button:hover {
            background-color: #218838;
        }
        .error {
            color: #dc3545;
            margin-top: 10px;
            padding: 10px;
            background-color: #f8d7da;
            border-radius: 5px;
        }
        .example {
            margin-top: 20px;
            padding: 10px;
            background-color: #f8f9fa;
            border-radius: 5px;
            font-size: 12px;
            color: #666;
        }
        .hidden {
            display: none;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Преобразователь адресов ISmart</h1>

        <form id="urlForm" onsubmit="return false;">
            <label for="urlInput">Введите адрес в формате:</label>
            <input type="text" id="urlInput" 
                   placeholder="https://edu.ismart.org/learn/69863b3054f5ed00074a2ea1/5a439fcfe4952e0019d5913c/5ef1b652250d56001b4f771b/6750c513147305000808da40/"
                   value="https://edu.ismart.org/learn/69863b3054f5ed00074a2ea1/5a439fcfe4952e0019d5913c/5ef1b652250d56001b4f771b/6750c513147305000808da40/">

            <button type="button" onclick="convertUrl()">Изменить адрес</button>
        </form>

        <div id="result" class="result hidden">
            <div class="result-label">Преобразованный адрес:</div>
            <div id="urlContainer" class="url-container"></div>
            <button id="copyBtn" class="copy-button" onclick="copyToClipboard()">📋 Копировать ссылку</button>
        </div>

        <div id="error" class="error hidden"></div>

        <div class="example">
            <strong>Пример:</strong><br>
            Вход: https://edu.ismart.org/learn/69863b3054f5ed00074a2ea1/5a439fcfe4952e0019d5913c/5ef1b652250d56001b4f771b/6750c513147305000808da40/<br>
            Выход: https://edu.ismart.org/design/tasks?classId=5ef1b652250d56001b4f771b&themeId=69863b3054f5ed00074a2ea1&subThemeId=6750c513147305000808da40&page=1&subjectId=5a439fcfe4952e0019d5913c&studyProgram=
        </div>
    </div>

    <script>
        let currentUrl = '';

        async function convertUrl() {
            const urlInput = document.getElementById('urlInput').value;
            const resultDiv = document.getElementById('result');
            const errorDiv = document.getElementById('error');
            const urlContainer = document.getElementById('urlContainer');

            // Скрываем предыдущие результаты
            resultDiv.classList.add('hidden');
            errorDiv.classList.add('hidden');

            if (!urlInput) {
                errorDiv.textContent = 'Пожалуйста, введите адрес';
                errorDiv.classList.remove('hidden');
                return;
            }

            try {
                const response = await fetch('/convert', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({url: urlInput})
                });

                const data = await response.json();

                if (data.error) {
                    errorDiv.textContent = data.error;
                    errorDiv.classList.remove('hidden');
                } else {
                    currentUrl = data.converted_url;

                    // Создаем ссылку
                    const link = document.createElement('a');
                    link.href = currentUrl;
                    link.textContent = currentUrl;
                    link.target = '_blank';
                    link.rel = 'noopener noreferrer';

                    // Очищаем и добавляем ссылку
                    urlContainer.innerHTML = '';
                    urlContainer.appendChild(link);

                    // Показываем результат
                    resultDiv.classList.remove('hidden');
                }
            } catch (error) {
                errorDiv.textContent = 'Ошибка при преобразовании: ' + error.message;
                errorDiv.classList.remove('hidden');
            }
        }

        function copyToClipboard() {
            if (!currentUrl) {
                alert('Нет ссылки для копирования');
                return;
            }

            // Копируем в буфер обмена
            navigator.clipboard.writeText(currentUrl).then(() => {
                const copyBtn = document.getElementById('copyBtn');
                const originalText = copyBtn.innerHTML;
                copyBtn.innerHTML = '✅ Скопировано!';
                setTimeout(() => {
                    copyBtn.innerHTML = originalText;
                }, 2000);
            }).catch(err => {
                console.error('Ошибка копирования:', err);
                alert('Не удалось скопировать ссылку. Выделите и скопируйте вручную.');
            });
        }

        // Обработка Enter
        document.getElementById('urlInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                convertUrl();
            }
        });
    </script>
</body>
</html>
'''


def convert_url(url):
    """Преобразует URL из формата learn в формат design/tasks"""
    # Регулярное выражение для извлечения ID из URL
    pattern = r'https://edu\.ismart\.org/learn/([a-f0-9]+)/([a-f0-9]+)/([a-f0-9]+)/([a-f0-9]+)/?'

    match = re.match(pattern, url)

    if not match:
        return None, "Неверный формат адреса. Ожидается: https://edu.ismart.org/learn/themeId/subjectId/classId/subThemeId/"

    theme_id = match.group(1)  # 69863b3054f5ed00074a2ea1
    subject_id = match.group(2)  # 5a439fcfe4952e0019d5913c
    class_id = match.group(3)  # 5ef1b652250d56001b4f771b
    sub_theme_id = match.group(4)  # 6750c513147305000808da40

    # Формируем новый URL
    new_url = (f"https://edu.ismart.org/design/tasks"
               f"?classId={class_id}"
               f"&themeId={theme_id}"
               f"&subThemeId={sub_theme_id}"
               f"&page=1"
               f"&subjectId={subject_id}"
               f"&studyProgram=")

    return new_url, None


@app.route('/')
def index():
    """Главная страница"""
    return render_template_string(HTML_TEMPLATE)


@app.route('/convert', methods=['POST'])
def convert():
    """API endpoint для преобразования URL"""
    try:
        data = request.get_json()
        url = data.get('url', '')

        converted_url, error = convert_url(url)

        if error:
            return jsonify({'error': error}), 400

        return jsonify({'converted_url': converted_url})

    except Exception as e:
        return jsonify({'error': f'Внутренняя ошибка сервера: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)