import requests

base_url = 'http://localhost:8888'

# 先登录获取 token
login_response = requests.post(f'{base_url}/api/auth/login', json={
    'username': 'admin',
    'password': 'admin123'
})
print('登录响应:', login_response.status_code)
if login_response.status_code == 200:
    token = login_response.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    
    # 测试项目 API
    projects = requests.get(f'{base_url}/api/projects', headers=headers)
    print('项目 API:', projects.status_code)
    if projects.status_code == 200:
        print('项目列表:', projects.json())
    
    # 测试密钥验证 API
    validate = requests.post(f'{base_url}/api/album-keys/validate', params={'key': 'ED0W1CEI'}, headers=headers)
    print('密钥验证:', validate.status_code)
    if validate.status_code == 200:
        print('验证结果:', validate.json())
    else:
        print('验证失败:', validate.text)
    
    # 测试获取可访问相册
    accessible = requests.get(f'{base_url}/api/album-keys/accessible-albums', headers=headers)
    print('可访问相册:', accessible.status_code)
    if accessible.status_code == 200:
        print('相册列表:', accessible.json())
    else:
        print('获取失败:', accessible.text)
else:
    print('登录失败:', login_response.text)