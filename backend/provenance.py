"""Bounded, credential-free provenance for successful local model requests.

Labels are supplied by the operator or inference service; they do not attest weights.
Digests identify exact inputs/prompts, not anonymized data or deterministic execution.
"""
import hashlib, uuid

ADAPTER_VERSION='0.6.1'
PROMPT_VERSION='pv-extraction-v1'

def text_digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def model_label(value,limit=200,required=False):
    if value is None and not required:return None
    if not isinstance(value,str) or len(value)>limit or any(ord(c)<32 or ord(c)==127 for c in value):
        raise ValueError('Neispravna oznaka modela ili konfiguracije.')
    value=value.strip()
    if required and not value:raise ValueError('Nedostaje oznaka modela.')
    return value or None

def deployment_labels(config):
    return {'requestedModel':model_label(config.get('name'),required=True),
      'declaredRevision':model_label(config.get('revision'),160),
      'declaredQuantization':model_label(config.get('quantization'),80),
      'declaredRuntime':model_label(config.get('runtime'),160)}

def analysis_manifest(text,system,parameters,labels,body,started,completed,duration_ms):
    try:reported=model_label(body.get('model'))
    except ValueError:reported=None
    return {'schemaVersion':1,'runId':str(uuid.uuid4()),'kind':'model','adapterVersion':ADAPTER_VERSION,
      'promptVersion':PROMPT_VERSION,'promptSha256':text_digest(system),'inputSha256':text_digest(text),
      'inputCharacters':len(text),'startedAt':started,'completedAt':completed,'durationMs':duration_ms,
      **labels,'reportedModel':reported,'parameters':dict(parameters)}
