#!/usr/bin/env python3
"""Prepare a separate VPS import; never edits the tested local Wait workflow."""
import argparse, json
from pathlib import Path


def prepare(workflow, approvers):
    if not approvers or any(not x.isdigit() for x in approvers.split(',')):
        raise ValueError('Provide a comma-separated Telegram user-ID allowlist')
    w = json.loads(json.dumps(workflow))
    nodes = {n['name']: n for n in w['nodes']}
    n = nodes['Minta Approval Tim Finance']
    n['webhookId'] = nodes['Tunggu Keputusan Finance']['webhookId']
    n['parameters'] = {
        'resource': 'message', 'operation': 'sendAndWait',
        'chatId': n['parameters']['chatId'], 'responseType': 'approval',
        'message': '=💸 Refund approval needed\n\n📋 Order: {{ $json.order_id }}\n💰 Amount: Rp{{ Number($json.amount).toLocaleString("id-ID") }}\n\nThis exceeds the Rp100.000 automatic refund limit. No refund has been paid yet.\n\nChoose Approve refund or Decline refund below. This is a mock test; no real money is transferred.',
        'approvalOptions': {'values': {'approvalType': 'double', 'approveLabel': '✅ Approve refund', 'disapproveLabel': '🚫 Decline refund'}},
        'chatApproval': True, 'approverIds': approvers,
        'unauthorizedReplyText': 'Only the registered Finance approver can decide this refund.',
        'postDecisionBehavior': 'showOutcome', 'options': {'appendAttribution': False},
    }
    # A failed send can have an unknown delivery outcome; avoid duplicate approval messages.
    n.pop('retryOnFail', None)
    n.pop('maxTries', None)
    n.pop('waitBetweenTries', None)
    nodes['Simpan Keputusan Finance']['parameters']['options']['queryReplacement'] = (
        '={{ [$("Catat Tindakan Idempotent").first().json.key,'
        '$json.data?.responder?.source === "telegram" && typeof $json.data?.approved === "boolean" '
        '? ($json.data.approved ? "approve" : "decline") : "invalid",'
        '$json.data?.responder?.source === "telegram" ? String($json.data.responder.id) : ""] }}'
    )
    # Native Send and Wait owns the pause and authenticates callback sender identity.
    w['nodes'] = [n for n in w['nodes'] if n['name'] != 'Tunggu Keputusan Finance']
    w['connections'].pop('Tunggu Keputusan Finance', None)
    w['connections']['Minta Approval Tim Finance'] = {'main': [[{'node': 'Simpan Keputusan Finance', 'type': 'main', 'index': 0}]]}
    reject = {
        'id': 'finance-native-identity-rejected', 'name': 'Stop Invalid Finance Identity',
        'type': 'n8n-nodes-base.code', 'typeVersion': 2, 'position': [2000, 800],
        'parameters': {'jsCode': 'throw new Error("Finance response lacked a verified allowlisted Telegram identity; approval remains pending and no payment was started.");'},
    }
    w['nodes'].append(reject)
    w['connections']['Invalid Decision Still Pending?']['main'][0] = [{'node': reject['name'], 'type': 'main', 'index': 0}]
    names = {n['name'] for n in w['nodes']}
    for src, conns in w['connections'].items():
        assert src in names, src
        for branches in conns.values():
            for branch in branches:
                for edge in branch:
                    assert edge['node'] in names, edge
    return w

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--approvers', required=True)
    a = p.parse_args()
    w = prepare(json.loads(a.source.read_text()), a.approvers)
    a.output.write_text(json.dumps(w, ensure_ascii=False, indent=2) + '\n')
    a.output.chmod(0o600)
    print('Prepared native Finance approval variant; live HTTPS testing is still required.')
