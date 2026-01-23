import re

async def get_inner_data(session, response_json, template):
    outload_data = dict()
    add_request_key = template.get('add_request_key')
    outload_data_key = template.get('outload_data_key')
    key_to_name = template.get('key_to_name')

    # Извлекаем ID из поля url
    url = response_json.get('url', '')
    match = re.search(r'/people/(\d+)/', url)
    if match:
        outload_data['id'] = int(match.group(1))
    else:
        outload_data['id'] = None

    for key in add_request_key + outload_data_key:
        inner_request_data = response_json.get(key)
        if key in outload_data_key:
            key_value = inner_request_data if inner_request_data != [] else ''
            outload_data.setdefault(key, key_value)
            continue

        if isinstance(inner_request_data, str) and inner_request_data != '':
            url_list = [inner_request_data]
        else:
            url_list = inner_request_data or []

        needed_key = key_to_name.get(key)
        needed_values = []

        if url_list:
            for url in url_list:
                try:
                    ad_response = await session.get(url)
                    ad_response.raise_for_status()
                    add_response_json = await ad_response.json()
                    value = add_response_json.get(needed_key, '')
                    needed_values.append(str(value))
                except Exception as e:
                    print(f"Error fetching URL {url}: {e}")

        # Объединяем все полученные значения через запятую
        outload_data.setdefault(key, ', '.join(needed_values))

    return outload_data