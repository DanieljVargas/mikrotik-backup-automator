import librouteros
from datetime import datetime
import os

# ── Configuración ──────────────────────────────────────────
ROUTERS = [
    {'host': '192.168.16.3', 'username': 'admin', 'password': 'admin', 'name': 'Router-Principal'},
    # Agrega más routers aquí:
    # {'host': '192.168.16.4', 'username': 'admin', 'password': 'pass', 'name': 'Router-Sucursal'},
]

BACKUP_DIR    = 'backups'
MAX_BACKUPS   = 5   # Máximo de backups por router
REPORT_FILE   = 'backup_report.txt'
# ───────────────────────────────────────────────────────────

def connect(router):
    try:
        api = librouteros.connect(
            router['host'],
            username=router['username'],
            password=router['password']
        )
        return api
    except Exception as e:
        return None

def get_router_info(api):
    identity  = list(api('/system/identity/print'))
    resources = list(api('/system/resource/print'))
    return {
        'name'   : identity[0]['name'],
        'version': resources[0]['version'],
        'board'  : resources[0]['board-name'],
        'uptime' : resources[0]['uptime'],
    }

def export_config(api):
    result = list(api('/export'))
    return '\n'.join([line.get('ret', '') for line in result])

def save_backup(config_text, router_name):
    folder = os.path.join(BACKUP_DIR, router_name)
    os.makedirs(folder, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename  = os.path.join(folder, f"{router_name}_{timestamp}.rsc")

    with open(filename, 'w') as f:
        f.write(config_text)

    return filename

def cleanup_old_backups(router_name, max_backups):
    """Elimina backups antiguos, conserva solo los últimos N"""
    folder = os.path.join(BACKUP_DIR, router_name)
    if not os.path.exists(folder):
        return

    files = sorted([
        os.path.join(folder, f) for f in os.listdir(folder) if f.endswith('.rsc')
    ])

    while len(files) > max_backups:
        os.remove(files.pop(0))

def save_report(results):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    lines = [
        "=" * 50,
        f"  Backup Report — {timestamp}",
        "=" * 50,
    ]

    for r in results:
        status = "✓ SUCCESS" if r['success'] else "✗ FAILED"
        lines.append(f"\n[{status}] {r['label']} ({r['host']})")
        if r['success']:
            lines.append(f"  Board   : {r['board']}")
            lines.append(f"  Version : {r['version']}")
            lines.append(f"  Uptime  : {r['uptime']}")
            lines.append(f"  File    : {r['filepath']}")
        else:
            lines.append(f"  Error   : {r['error']}")

    total   = len(results)
    success = sum(1 for r in results if r['success'])
    lines.append(f"\n{'=' * 50}")
    lines.append(f"  Total: {success}/{total} successful")
    lines.append("=" * 50)

    report_text = '\n'.join(lines)
    print(report_text)

    with open(REPORT_FILE, 'w', encoding='utf-8') as f:
        f.write(report_text)

def backup_router(router):
    label  = router.get('name', router['host'])
    result = {'host': router['host'], 'label': label, 'success': False}

    api = connect(router)
    if not api:
        result['error'] = 'Connection failed'
        return result

    try:
        info     = get_router_info(api)
        config   = export_config(api)
        filepath = save_backup(config, label)
        cleanup_old_backups(label, MAX_BACKUPS)

        result.update({
            'success' : True,
            'board'   : info['board'],
            'version' : info['version'],
            'uptime'  : info['uptime'],
            'filepath': filepath,
        })

    except Exception as e:
        result['error'] = str(e)

    return result

def main():
    print(f"\nRunning backup for {len(ROUTERS)} router(s)...\n")
    results = [backup_router(r) for r in ROUTERS]
    save_report(results)
    print(f"\nReport saved to: {REPORT_FILE}")

if __name__ == '__main__':
    main()