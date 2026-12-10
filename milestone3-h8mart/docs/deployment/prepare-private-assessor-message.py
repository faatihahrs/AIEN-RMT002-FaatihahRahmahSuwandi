#!/usr/bin/env python3
"""Create the instructor access message privately on the VPS; never print its token."""
from pathlib import Path
import subprocess,json
try:
 subprocess.run(['docker','exec','h8mart-ops-n8n-1','sh','-c','umask 077; n8n export:credentials --id=h8martWebhook --decrypted --output=/tmp/h8-assessor-credential.json'],check=True,stdout=subprocess.DEVNULL)
 data=json.loads(subprocess.check_output(['docker','exec','h8mart-ops-n8n-1','cat','/tmp/h8-assessor-credential.json'],text=True))[0]['data']
finally:subprocess.run(['docker','exec','h8mart-ops-n8n-1','rm','-f','/tmp/h8-assessor-credential.json'],stdout=subprocess.DEVNULL)
p=Path('/home/ubuntu/h8mart-deploy-20261210/assessor-message-private.txt')
p.write_text('Milestone P3 · Faatihah Rahmah Suwandi\n\nRepository: https://github.com/faatihahrs/AIEN-RMT002-FaatihahRahmahSuwandi/tree/main/milestone3-h8mart\nBase URL: https://h8mart-aien2frs.duckdns.org\nWF1: /webhook/h8mart-order-created\nWF3: /webhook/h8mart-merchant-question\nWF4: /webhook/h8mart-compensation\nHeader: '+data['name']+'\nPrivate assessment token: '+data['value']+'\nTelegram bot: @aien2frs_bot\nPrivate merchant chat: implemented and tested, registered test merchant M003.\n\nStock synced on VPS; schedules disabled for marking. Required Production webhooks remain published. VPS stays running until marking is complete.\n')
p.chmod(0o600)
print('Private instructor message prepared at:',p)
print('Copy it only into the instructor private DM. Do not paste it into this chat, public channels, screenshots or Git.')
