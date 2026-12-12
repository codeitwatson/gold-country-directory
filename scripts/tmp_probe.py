import requests, os
S = requests.Session(); S.headers['User-Agent'] = 'GoldCountryDirectoryBot/1.0 (+https://goldcountrylocal.com)'
u = 'https://res.cloudinary.com/micronetonline/image/upload/f_auto/c_crop,h_500,w_500,x_0,y_0/q_auto/v1791324260/tenants/a8203dc3-7f11-488d-aa02-2058c244e57c/3a332514acf14b8ba186398bca5f6b41/CoreMap-Builds-Logo.png'
r = S.get(u, timeout=60, headers={'Accept': 'image/png'}); print(r.status_code, r.headers.get('content-type'), len(r.content))
os.makedirs('logos/manual', exist_ok=True); open('logos/manual/coremap-builds.src', 'wb').write(r.content)
