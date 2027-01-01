"""Reproduce the Cloudflare snapshot from a full public checkout."""
import argparse
import hashlib
import json

from build_static import ROOT, build

# Published evidence_identity.mjs from Worker version 0229fc29.
MODEL_SHA256 = '8da7ecbe3ce4c4242fcb99c0d18ba7b2aed902f9055b20f254d0b1333582ae04'


def build_public(output):
    output = build(output)
    model = output / 'api/model.json'
    evidence = json.loads(model.read_bytes())
    if evidence['preseason_team_context'] is None:
        # The public checkout omits the raw season totals used by the private runner.
        evidence['preseason_team_context'] = json.loads((ROOT / 'preseason_public_context.json').read_bytes())
    body = json.dumps(evidence, separators=(',', ':'), allow_nan=False).encode()
    if hashlib.sha256(body).hexdigest() != MODEL_SHA256:
        raise ValueError('Public evidence differs from the pinned Cloudflare release')
    model.write_bytes(body)
    (output / 'evidence_identity.mjs').write_text(f"export const evidenceSha256='{MODEL_SHA256}';\n")
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    print('Public export:', build_public(parser.parse_args().output))
