"""One synthetic three-owner program with HTTP observers (urls are loopback placeholders)."""
def http(url, model, **body):
    return {'$read': 'http@1', 'binding': {'request': {'method': 'POST', 'url': url, 'body': {'model': model, **body}},
            'decode': {'mode': 'json_fields', 'fields': {'hole': '/hole', 'seam': '/seam'}}}, 'returns': {'Record': {'hole': 'Bool', 'seam': 'Bool'}}}
def policy(url='http://127.0.0.1:9/x'):
    return {'id': 'duty-demo', 'clauses': {'hole': '..', 'seam': '..', 'stain': '..', 'unused': '..', 'window': '..', 'design': '..'},
      'bases': {f'{url}|vision-a': 'vlm', f'{url}|patch-b': 'patch'},
      'inputs': {**{k: {'type': 'Bool', 'family': f} for k, f in {'periodic': 'signal', 'samePattern': 'page', 'paperShows': 'buyer', 'tagSeen': 'ocr',
                 'admits': 'chat', 'inWindow': 'clock', 'stainHead': 'texture', 'stainWipes': 'buyer', 'wash': 'expert'}.items()},
                 'skuCluster': {'type': 'Integer', 'flow': 'prior'}, 'shopRisk': {'type': 'Integer', 'flow': 'prior'}},
      'facts': {'through_hole': {'clause': 'hole'}, 'seam_open': {'clause': 'seam'}, 'stained': {'clause': 'stain'}, 'unused': {'clause': 'unused'},
                'in_window': {'clause': 'window', 'single_source': True}, 'design_feature': {'clause': 'design'}},
      'mechanisms': {'hole': {'clause': 'hole', 'all': ['through_hole', 'unused', 'in_window'], 'none': ['design_feature']},
                     'seam': {'clause': 'seam', 'all': ['seam_open', 'unused', 'in_window']},
                     'stain': {'clause': 'stain', 'all': ['stained', 'unused', 'in_window']}}}
def reading(url='http://127.0.0.1:9/x'):
    z = lambda f: [f'=effects.zoom{i}.{f}' for i in (1, 2, 3)]
    return {'effects': {**{f'zoom{i}': http(url, 'vision-a', crop=i) for i in (1, 2, 3)}, 'texture': http(url, 'patch-b')},
      'readings': {
        'through_hole': {'accept': 5, 'reject': 3, 'for': [{'reads': z('hole'), 'score': [0, 0, 1, 2]}, {'reads': ['=effects.texture.hole'], 'score': [0, 3]}, {'reads': ['=inputs.paperShows'], 'score': [0, 4]}],
                         'against': [{'reads': ['=inputs.periodic'], 'score': [0, 3]}]},
        'seam_open': {'accept': 5, 'reject': 3, 'for': [{'reads': z('seam'), 'score': [0, 0, 1, 2]}, {'reads': ['=effects.texture.seam'], 'score': [0, 3]}, {'reads': ['=inputs.paperShows'], 'score': [0, 4]}], 'against': []},
        'stained': {'accept': 4, 'reject': 2, 'for': [{'reads': ['=inputs.stainHead'], 'score': [0, 3]}, {'reads': ['=inputs.wash'], 'score': [0, 3]}], 'against': [{'reads': ['=inputs.stainWipes'], 'score': [0, 2]}]},
        'unused': {'accept': 2, 'reject': 1, 'for': [{'reads': ['=inputs.tagSeen'], 'score': [0, 1]}, {'reads': ['=inputs.admits'], 'score': [0, 1]}, {'reads': ['=inputs.paperShows'], 'score': [0, 1]}], 'against': []},
        'in_window': {'accept': 1, 'reject': 1, 'for': [{'reads': ['=inputs.inWindow'], 'score': [0, 1]}], 'against': []},
        'design_feature': {'accept': 3, 'reject': 1, 'for': [{'reads': ['=inputs.periodic'], 'score': [0, 2]}, {'reads': ['=inputs.samePattern'], 'score': [0, 2]}], 'against': []}},
      'plan': {'paper_photo': {'resolves': ['through_hole', 'seam_open', 'unused'], 'value': {'$if': '=inputs.skuCluster >= 3', 'then': 120, 'else': -15}}}}
