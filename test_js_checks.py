import unittest
from js_pointer import escape, join, resolve, PointerError
from js_schema import compile_schema, SchemaError
from js_checks import type_name, equal, is_multiple
from js_validate import validate, is_valid, Issue
from js_defaults import apply_defaults


def _issues(schema, value):
    return validate(compile_schema(schema), value)


def _ok(schema, value):
    return is_valid(compile_schema(schema), value)


def _rules(issues):
    return sorted(i.rule for i in issues)


TREE = {
    '$defs': {'node': {'type': 'object', 'properties': {
        'v': {'type': 'integer'},
        'children': {'type': 'array', 'items': {'$ref': '#/$defs/node'}}}}},
    '$ref': '#/$defs/node',
}


class PointerTests(unittest.TestCase):
    def test_escape_tilde_then_slash(self):
        '''escape: once '~' -> '~0', sonra '/' -> '~1' (escape('a/b~c') = 'a~1b~0c', escape('~1') = '~01').'''
        self.assertEqual(escape('a/b~c'), 'a~1b~0c')
        self.assertEqual(escape('~1'), '~01')

    def test_join_empty_list(self):
        '''join([]) bos metin '' dondurur.'''
        self.assertEqual(join([]), '')

    def test_join_escapes_and_formats_ints(self):
        "join(['a/b', 0]) must return '/a~1b/0' (integer parts as decimal text) and join(['x']) must return '/x'; join([]) returns ''."
        self.assertEqual(join(['a/b', 0]), '/a~1b/0')
        self.assertEqual(join(['x']), '/x')

    def test_resolve_nested_value(self):
        '''resolve({'a': [1, {'b': 2}]}, '/a/1/b') degeri 2 dondurur.'''
        self.assertEqual(resolve({'a': [1, {'b': 2}]}, '/a/1/b'), 2)

    def test_resolve_empty_pointer_whole_document(self):
        '''resolve(belge, '') tum belgeyi dondurur.'''
        doc = {'a': [1, 2]}
        self.assertEqual(resolve(doc, ''), doc)

    def test_resolve_unescapes_tokens(self):
        '''resolve '~1' ve '~0' kaclarini cozer: resolve({'a/b': {'c~d': 5}}, '/a~1b/c~0d') == 5.'''
        self.assertEqual(resolve({'a/b': {'c~d': 5}}, '/a~1b/c~0d'), 5)

    def test_resolve_index_zero_first_element(self):
        '''Dizi indeksi '0' ilk ogeyi dondurur: resolve([7, 8], '/0') == 7.'''
        self.assertEqual(resolve([7, 8], '/0'), 7)

    def test_resolve_missing_key_raises(self):
        '''Olmayan anahtar PointerError firlatir (resolve({'a': 1}, '/b')).'''
        with self.assertRaises(PointerError):
            resolve({'a': 1}, '/b')

    def test_resolve_index_out_of_range_raises(self):
        '''Dizi sinirinin disindaki indeks PointerError firlatir (resolve([1, 2], '/2')).'''
        with self.assertRaises(PointerError):
            resolve([1, 2], '/2')

    def test_resolve_dash_index_invalid(self):
        ''''-' dizi indeksi gecersizdir ve PointerError firlatir.'''
        with self.assertRaises(PointerError):
            resolve([1], '/-')

    def test_resolve_leading_zero_index_invalid(self):
        '''Basinda sifir olan '01' dizi indeksi PointerError firlatir.'''
        with self.assertRaises(PointerError):
            resolve([1, 2, 3], '/01')

    def test_resolve_descend_scalar_raises(self):
        '''Skaler bir degerin icine inen yol ({'a': 1}, '/a/b') PointerError firlatir.'''
        with self.assertRaises(PointerError):
            resolve({'a': 1}, '/a/b')

    def test_resolve_without_leading_slash_raises(self):
        ''''/' ile baslamayan bos olmayan isaretci ('a') PointerError firlatir.'''
        with self.assertRaises(PointerError):
            resolve({'a': 1}, 'a')

    def test_pointer_error_is_value_error(self):
        '''PointerError, ValueError'in alt sinifidir.'''
        self.assertTrue(issubclass(PointerError, ValueError))


class CheckTests(unittest.TestCase):
    def test_type_name_each_kind(self):
        '''type_name: None 'null', True 'boolean', 1 'integer', 1.5 'number', 'a' 'string', [] 'array', {} 'object'.'''
        self.assertEqual(type_name(None), 'null')
        self.assertEqual(type_name(True), 'boolean')
        self.assertEqual(type_name(1), 'integer')
        self.assertEqual(type_name(1.5), 'number')
        self.assertEqual(type_name('a'), 'string')
        self.assertEqual(type_name([]), 'array')
        self.assertEqual(type_name({}), 'object')

    def test_bool_is_not_number(self):
        '''bool sayi degildir: type_name(False) 'boolean', type_name(0) 'integer'.'''
        self.assertEqual(type_name(False), 'boolean')
        self.assertEqual(type_name(0), 'integer')

    def test_integral_float_is_integer(self):
        '''1.0 'integer' sayilir; 1.5 'number' kalir.'''
        self.assertEqual(type_name(1.0), 'integer')
        self.assertEqual(type_name(1.5), 'number')

    def test_equal_int_and_float(self):
        '''equal(1, 1.0) ve equal(1.0, 1) True dondurur.'''
        self.assertTrue(equal(1, 1.0))
        self.assertTrue(equal(1.0, 1))

    def test_equal_int_and_bool_differ(self):
        '''equal(1, True) ve equal(0, False) False dondurur.'''
        self.assertFalse(equal(1, True))
        self.assertFalse(equal(0, False))

    def test_equal_ignores_key_order_nested(self):
        '''Ic ice dict'te anahtar sirasi ve 1/1.0 farki esitligi bozmaz.'''
        a = {'a': {'x': 1, 'y': [1, {'p': 1, 'q': 2}]}}
        b = {'a': {'y': [1, {'q': 2, 'p': 1}], 'x': 1.0}}
        self.assertTrue(equal(a, b))

    def test_equal_detects_different_nested_values(self):
        '''Sirasi farkli listeler ve farkli ic degerler esit degildir.'''
        self.assertFalse(equal([1, 2], [2, 1]))
        self.assertFalse(equal({'a': [1]}, {'a': [2]}))

    def test_is_multiple_decimal_exact(self):
        '''is_multiple(0.3, 0.1) True; is_multiple(0.35, 0.1) False (ondalik yazimla tam hesap).'''
        self.assertTrue(is_multiple(0.3, 0.1))
        self.assertFalse(is_multiple(0.35, 0.1))

    def test_is_multiple_huge_float_by_half(self):
        '''is_multiple(1e308, 0.5) True.'''
        self.assertTrue(is_multiple(1e308, 0.5))

    def test_is_multiple_integers(self):
        '''is_multiple(6, 2) True; is_multiple(7, 2) False.'''
        self.assertTrue(is_multiple(6, 2))
        self.assertFalse(is_multiple(7, 2))


class SchemaTests(unittest.TestCase):
    def test_unknown_keyword_pointer(self):
        '''Bilinmeyen anahtar SchemaError firlatir; pointer '/bogus' (anahtarin yeri).'''
        with self.assertRaises(SchemaError) as cm:
            compile_schema({'bogus': 1})
        self.assertEqual(cm.exception.pointer, '/bogus')

    def test_nested_unknown_keyword_pointer(self):
        '''Ic ice bilinmeyen anahtar icin pointer '/properties/a/foo' olur.'''
        with self.assertRaises(SchemaError) as cm:
            compile_schema({'properties': {'a': {'foo': 1}}})
        self.assertEqual(cm.exception.pointer, '/properties/a/foo')

    def test_negative_min_length_pointer(self):
        '''Negatif minLength SchemaError firlatir; pointer '/properties/a/minLength'.'''
        with self.assertRaises(SchemaError) as cm:
            compile_schema({'properties': {'a': {'type': 'string', 'minLength': -1}}})
        self.assertEqual(cm.exception.pointer, '/properties/a/minLength')

    def test_multiple_of_zero_and_negative_rejected(self):
        '''multipleOf 0 ve negatif deger SchemaError firlatir.'''
        with self.assertRaises(SchemaError):
            compile_schema({'multipleOf': 0})
        with self.assertRaises(SchemaError):
            compile_schema({'multipleOf': -2})

    def test_empty_any_of_rejected(self):
        '''Bos anyOf SchemaError firlatir.'''
        with self.assertRaises(SchemaError):
            compile_schema({'anyOf': []})

    def test_bad_pattern_rejected(self):
        '''Derlenmeyen pattern ('(') SchemaError firlatir.'''
        with self.assertRaises(SchemaError):
            compile_schema({'pattern': '('})

    def test_wrong_type_keyword_value_rejected(self):
        '''Yanlis turde anahtar degeri (type: 5, minLength: '3') SchemaError firlatir.'''
        with self.assertRaises(SchemaError):
            compile_schema({'type': 5})
        with self.assertRaises(SchemaError):
            compile_schema({'minLength': '3'})

    def test_schema_error_is_value_error(self):
        '''SchemaError, ValueError'in alt sinifidir.'''
        self.assertTrue(issubclass(SchemaError, ValueError))

    def test_unresolvable_ref_pointer(self):
        "compile_schema must raise SchemaError for an unresolvable $ref such as '#/$defs/missing' with pointer '/properties/a/$ref' (the key's location in the schema)."
        with self.assertRaises(SchemaError) as cm:
            compile_schema({'properties': {'a': {'$ref': '#/$defs/missing'}}})
        self.assertEqual(cm.exception.pointer, '/properties/a/$ref')

    def test_external_ref_rejected(self):
        '''Ayni semaya bakmayan $ref ('other.json#/x') SchemaError firlatir.'''
        with self.assertRaises(SchemaError):
            compile_schema({'$ref': 'other.json#/x'})

    def test_self_ref_without_data_rejected(self):
        '''{'$ref': '#'} hic veri tuketmeden kendine doner: SchemaError.'''
        with self.assertRaises(SchemaError):
            compile_schema({'$ref': '#'})

    def test_allof_loop_rejected(self):
        '''allOf uzerinden veri tuketmeden kendine donen $ref SchemaError firlatir.'''
        with self.assertRaises(SchemaError):
            compile_schema({'allOf': [{'$ref': '#'}]})

    def test_recursive_tree_compiles_and_validates(self):
        '''Agac gibi ozyinelemeli sema derlenir; gecerli agac True, bozuk dugum (v: 'x') False.'''
        good = {'v': 1, 'children': [{'v': 2, 'children': []}]}
        bad = {'v': 1, 'children': [{'v': 'x', 'children': []}]}
        self.assertTrue(_ok(TREE, good))
        self.assertFalse(_ok(TREE, bad))

    def test_ref_siblings_applied(self):
        '''$ref'in yanindaki minLength da uygulanir: 'ab' gecersiz, 'abc' gecerli.'''
        s = {'$defs': {'s': {'type': 'string'}}, '$ref': '#/$defs/s', 'minLength': 3}
        self.assertFalse(_ok(s, 'ab'))
        self.assertTrue(_ok(s, 'abc'))

    def test_compile_keeps_input_and_is_independent(self):
        '''compile_schema girdiyi degistirmez; derlenmis sema sonradan degisen girdiden etkilenmez.'''
        s = {'type': 'string', 'minLength': 1}
        c = compile_schema(s)
        self.assertEqual(s, {'type': 'string', 'minLength': 1})
        s['type'] = 'integer'
        self.assertTrue(is_valid(c, 'x'))
        self.assertFalse(is_valid(c, 1))

    def test_type_list_accepts_listed_names(self):
        '''type liste ise listedeki herhangi bir tur gecerlidir: ['string', 'null'] icin None ve 'x' gecerli, 1 gecersiz.'''
        s = {'type': ['string', 'null']}
        self.assertTrue(_ok(s, None))
        self.assertTrue(_ok(s, 'x'))
        self.assertFalse(_ok(s, 1))

    def test_zero_min_length_accepted(self):
        '''minLength 0 kabul edilir ve '' gecerlidir.'''
        self.assertTrue(_ok({'minLength': 0}, ''))

    def test_all_listed_keywords_compile_and_apply(self):
        '''Desteklenen anahtarlar birlikte derlenir; gecerli deger kabul, bozuk degerler (n: 2.25, s: 'xyz') ret edilir.'''
        big = {
            'type': 'object', 'title': 'T', 'description': 'D',
            'properties': {
                'n': {'type': 'number', 'minimum': 0, 'maximum': 10, 'exclusiveMinimum': -1,
                      'exclusiveMaximum': 11, 'multipleOf': 0.5},
                's': {'type': 'string', 'minLength': 1, 'maxLength': 5, 'pattern': '^a'},
                'l': {'type': 'array', 'items': {'type': 'integer'}, 'minItems': 1, 'maxItems': 3,
                      'uniqueItems': True, 'contains': {'const': 7}},
                'p': {'prefixItems': [{'type': 'string'}], 'items': {'type': 'integer'}},
                'e': {'enum': [1, 'a']},
            },
            'required': ['n'], 'additionalProperties': False, 'minProperties': 1, 'maxProperties': 5,
            'propertyNames': {'maxLength': 10}, 'dependentRequired': {'n': ['s']},
            'allOf': [{'required': ['n']}], 'anyOf': [{'type': 'object'}],
            'oneOf': [{'required': ['n']}, {'required': ['zz']}],
            'not': {'type': 'string'}, 'if': {'required': ['n']},
            'then': {'properties': {'n': {'type': 'number'}}}, 'else': {},
            '$defs': {'x': {'type': 'integer'}}, 'default': {},
        }
        good = {'n': 2, 's': 'abc', 'l': [7, 1], 'p': ['a', 1]}
        self.assertTrue(_ok(big, good))
        self.assertFalse(_ok(big, dict(good, n=2.25)))
        self.assertFalse(_ok(big, dict(good, s='xyz')))


class ValidateTests(unittest.TestCase):
    def test_issue_fields_positional(self):
        '''Issue(path, rule, schema_path, message) sirasiyla dort alani tutar.'''
        i = Issue('/a', 'type', '/properties/a/type', 'm')
        self.assertEqual(i.path, '/a')
        self.assertEqual(i.rule, 'type')
        self.assertEqual(i.schema_path, '/properties/a/type')
        self.assertEqual(i.message, 'm')

    def test_type_issue_fields(self):
        '''Tur hatasi: path '/a', rule 'type', schema_path '/properties/a/type', message bos olmayan metin.'''
        issues = _issues({'type': 'object', 'properties': {'a': {'type': 'integer'}}}, {'a': 'x'})
        self.assertEqual(len(issues), 1)
        i = issues[0]
        self.assertEqual(i.path, '/a')
        self.assertEqual(i.rule, 'type')
        self.assertEqual(i.schema_path, '/properties/a/type')
        self.assertIsInstance(i.message, str)
        self.assertTrue(len(i.message) > 0)

    def test_valid_gives_empty_list(self):
        '''Gecerli deger icin validate bos liste dondurur.'''
        s = compile_schema({'type': 'object', 'properties': {'a': {'type': 'integer'}}})
        self.assertEqual(validate(s, {'a': 1}), [])

    def test_is_valid_false_on_issue(self):
        '''Sorun varsa is_valid False, sorun yoksa True dondurur.'''
        s = compile_schema({'type': 'object', 'properties': {'a': {'type': 'integer'}}})
        self.assertFalse(is_valid(s, {'a': 'x'}))
        self.assertTrue(is_valid(s, {'a': 1}))

    def test_integer_type_accepts_integral_float(self):
        '''type 'integer' 1.0 degerini kabul eder, 1.5 icin tek sorun uretir.'''
        self.assertEqual(_issues({'type': 'integer'}, 1.0), [])
        self.assertEqual(len(_issues({'type': 'integer'}, 1.5)), 1)

    def test_number_type_accepts_integers(self):
        '''type 'number' tam sayilari da kabul eder; 2.5 kabul, 'x' ret.'''
        s = {'type': 'number'}
        self.assertTrue(_ok(s, 3))
        self.assertTrue(_ok(s, 2.5))
        self.assertFalse(_ok(s, 'x'))

    def test_bool_rejected_as_integer(self):
        '''True, 'integer' ve 'number' turlerinde kabul edilmez.'''
        self.assertFalse(_ok({'type': 'integer'}, True))
        self.assertFalse(_ok({'type': 'number'}, False))

    def test_json_null_and_boolean_values(self):
        '''None, True ve metin degerleri dogru ele alinir: type ['null', 'boolean'] icin None ve True gecerli, 'x' tek sorun.'''
        s = {'type': ['null', 'boolean']}
        self.assertEqual(_issues(s, None), [])
        self.assertEqual(_issues(s, True), [])
        self.assertEqual(len(_issues(s, 'x')), 1)

    def test_true_schema_accepts_everything(self):
        '''Schema True her degeri kabul eder; False her degeri reddeder.'''
        self.assertTrue(is_valid(compile_schema(True), None))
        self.assertTrue(is_valid(compile_schema(True), {'a': [1]}))
        self.assertFalse(is_valid(compile_schema(False), 1))

    def test_false_schema_root_rule_false(self):
        '''Kok False semasi: tek sorun, rule 'false', path '', message bos olmayan metin.'''
        issues = validate(compile_schema(False), 1)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].rule, 'false')
        self.assertEqual(issues[0].path, '')
        self.assertTrue(len(issues[0].message) > 0)

    def test_false_subschema_schema_path(self):
        '''Ic False semasi: path '/a', rule 'false', schema_path '/properties/a' (semanin kok yolu).'''
        issues = _issues({'properties': {'a': False}}, {'a': 1})
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].path, '/a')
        self.assertEqual(issues[0].rule, 'false')
        self.assertEqual(issues[0].schema_path, '/properties/a')

    def test_all_problems_reported(self):
        '''Ilk sorunda durulmaz: tur, minLength ve eksik required birlikte, uc sorun olarak raporlanir.'''
        s = {'type': 'object', 'properties': {'a': {'type': 'integer'}, 'b': {'minLength': 3}},
             'required': ['c']}
        issues = _issues(s, {'a': 'x', 'b': 'y'})
        self.assertEqual(len(issues), 3)
        self.assertEqual(set(_rules(issues)), {'type', 'minLength', 'required'})

    def test_required_one_issue_per_missing_name(self):
        '''Her eksik required adi icin nesnenin yerinde bir sorun; schema_path sira indeksiyle (0 tabanli) biter.'''
        issues = _issues({'required': ['a', 'b', 'c']}, {'b': 1})
        self.assertEqual(len(issues), 2)
        self.assertTrue(all(i.path == '' for i in issues))
        self.assertEqual(sorted(i.schema_path for i in issues), ['/required/0', '/required/2'])

    def test_required_nested_object_path(self):
        '''Ic nesnede eksik required: path '/o', schema_path '/properties/o/required/0'.'''
        issues = _issues({'properties': {'o': {'required': ['x']}}}, {'o': {}})
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].path, '/o')
        self.assertEqual(issues[0].schema_path, '/properties/o/required/0')

    def test_dependent_required_trigger_present(self):
        '''Tetikleyici 'a' varken eksik her ad icin bir sorun: schema_path '/dependentRequired/a/0' ve '/dependentRequired/a/1'.'''
        issues = _issues({'dependentRequired': {'a': ['b', 'c']}}, {'a': 1})
        self.assertEqual(len(issues), 2)
        self.assertEqual(_rules(issues), ['dependentRequired', 'dependentRequired'])
        self.assertTrue(all(i.path == '' for i in issues))
        self.assertEqual(sorted(i.schema_path for i in issues),
                         ['/dependentRequired/a/0', '/dependentRequired/a/1'])

    def test_dependent_required_trigger_absent(self):
        '''Tetikleyici yokken dependentRequired uygulanmaz: {}, {'b': 2} ve tam nesne icin bos liste.'''
        s = {'dependentRequired': {'a': ['b', 'c']}}
        self.assertEqual(_issues(s, {}), [])
        self.assertEqual(_issues(s, {'b': 2}), [])
        self.assertEqual(_issues(s, {'a': 1, 'b': 2, 'c': 3}), [])

    def test_additional_properties_false_each_extra(self):
        '''additionalProperties False: her fazla alan kendi yerinde ('/x', '/y') rule 'additionalProperties' sorunu.'''
        s = {'properties': {'a': {}}, 'additionalProperties': False}
        issues = _issues(s, {'a': 1, 'x': 2, 'y': 3})
        self.assertEqual(sorted(i.path for i in issues), ['/x', '/y'])
        self.assertEqual(_rules(issues), ['additionalProperties', 'additionalProperties'])

    def test_additional_properties_schema_for_extras(self):
        '''additionalProperties bir semaysa fazla alanlara uygulanir: 'x' icin tek 'type' sorunu, tanimli 'a' kontrol edilmez.'''
        s = {'properties': {'a': {}}, 'additionalProperties': {'type': 'integer'}}
        issues = _issues(s, {'a': 's', 'x': 't', 'y': 1})
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].path, '/x')
        self.assertEqual(issues[0].rule, 'type')

    def test_property_names_single_issue(self):
        '''propertyNames sorunu nesnenin yerinde tek sorun; ad 'abc' (uzun) bir kez raporlanir, {'ab': 1} gecerli.'''
        s = {'propertyNames': {'maxLength': 2}}
        issues = _issues(s, {'abc': 1, 'de': 2, 'xyz': 3})
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].rule, 'propertyNames')
        self.assertEqual(issues[0].path, '')
        self.assertEqual(_issues(s, {'ab': 1}), [])

    def test_contains_single_issue(self):
        '''contains hic eslesmezse tek sorun ('contains'); eslesme varsa veya dizi bossa durum buna gore.'''
        s = {'contains': {'type': 'integer'}}
        issues = _issues(s, ['a', 'b'])
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].rule, 'contains')
        self.assertEqual(issues[0].path, '')
        self.assertEqual(_issues(s, [1, 'a']), [])
        self.assertEqual(len(_issues(s, [])), 1)

    def test_items_after_prefix(self):
        '''items, prefixItems'dan sonraki ogelere uygulanir: ['a', 1, 'x'] icinde yalniz '/2' sorunlu.'''
        s = {'prefixItems': [{'type': 'string'}], 'items': {'type': 'integer'}}
        issues = _issues(s, ['a', 1, 'x'])
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].path, '/2')
        self.assertEqual(issues[0].rule, 'type')
        self.assertEqual(_issues(s, ['a', 1]), [])

    def test_items_all_when_no_prefix(self):
        '''prefixItems yoksa items tum ogelere uygulanir: [1, 'a', 2.5] icin '/1' ve '/2' sorunlari.'''
        issues = _issues({'items': {'type': 'integer'}}, [1, 'a', 2.5])
        self.assertEqual(sorted(i.path for i in issues), ['/1', '/2'])

    def test_min_max_items_edges(self):
        '''minItems 2 ve maxItems 3 sinirlari dahildir: [1, 2] ve [1, 2, 3] gecerli; [1] minItems, [1, 2, 3, 4] maxItems.'''
        s = {'minItems': 2, 'maxItems': 3}
        self.assertEqual(_issues(s, [1, 2]), [])
        self.assertEqual(_issues(s, [1, 2, 3]), [])
        self.assertEqual(_rules(_issues(s, [1])), ['minItems'])
        self.assertEqual(_rules(_issues(s, [1, 2, 3, 4])), ['maxItems'])

    def test_unique_items_equal_rule(self):
        '''uniqueItems equal kuralini kullanir: [1, 1.0] ve esit dict'ler tekrar sayilir; [1, True] tekrar degildir.'''
        s = {'uniqueItems': True}
        self.assertEqual(_rules(_issues(s, [1, 1.0])), ['uniqueItems'])
        self.assertEqual(_issues(s, [1, True]), [])
        self.assertEqual(len(_issues(s, [{'a': 1, 'b': 2}, {'b': 2, 'a': 1}])), 1)

    def test_enum_and_const_equal_rule(self):
        '''enum ve const equal kuralini kullanir: 1.0 enum [1, 'a'] icinde; True degildir; const ic ice 1.0 kabul.'''
        e = {'enum': [1, 'a']}
        self.assertTrue(_ok(e, 1.0))
        self.assertFalse(_ok(e, True))
        self.assertEqual(_rules(_issues(e, 'b')), ['enum'])
        c = {'const': {'a': [1]}}
        self.assertTrue(_ok(c, {'a': [1.0]}))
        self.assertFalse(_ok(c, {'a': [True]}))
        self.assertEqual(_rules(_issues(c, {'a': [2]})), ['const'])

    def test_minimum_maximum_inclusive(self):
        '''minimum 0 ve maximum 10 dahildir: 0 ve 10 gecerli; -1 'minimum', 11 'maximum' sorunu.'''
        s = {'minimum': 0, 'maximum': 10}
        self.assertTrue(_ok(s, 0))
        self.assertTrue(_ok(s, 10))
        self.assertEqual(_rules(_issues(s, -1)), ['minimum'])
        self.assertEqual(_rules(_issues(s, 11)), ['maximum'])

    def test_exclusive_bounds(self):
        '''exclusiveMinimum 0 ve exclusiveMaximum 10 haric: 1 ve 9 gecerli; 0 ve 10 kendi kurallariyla reddedilir.'''
        s = {'exclusiveMinimum': 0, 'exclusiveMaximum': 10}
        self.assertTrue(_ok(s, 1))
        self.assertTrue(_ok(s, 9))
        self.assertEqual(_rules(_issues(s, 0)), ['exclusiveMinimum'])
        self.assertEqual(_rules(_issues(s, 10)), ['exclusiveMaximum'])

    def test_keyword_ignores_other_types(self):
        '''Sayi ve dizi anahtarlari metne uygulanmaz: 'text' ve [] gecerli.'''
        s = {'minimum': 5, 'multipleOf': 2, 'minProperties': 3, 'pattern': 't'}
        self.assertTrue(_ok(s, 'text'))
        self.assertTrue(_ok(s, []))

    def test_multiple_of_decimal_in_validate(self):
        '''multipleOf 0.1: 0.3 gecerli; 0.35 tek 'multipleOf' sorunu.'''
        s = {'multipleOf': 0.1}
        self.assertTrue(_ok(s, 0.3))
        self.assertEqual(_rules(_issues(s, 0.35)), ['multipleOf'])

    def test_string_length_code_points(self):
        '''Uzunluk kod noktasiyla sayilir: tek kod noktali emoji minLength 2'yi karsilamaz, emoji + 'a' karsilar.'''
        s = {'minLength': 2, 'maxLength': 2}
        one = chr(0x1F600)
        self.assertTrue(_ok(s, one + 'a'))
        self.assertFalse(_ok(s, one))
        self.assertTrue(_ok(s, 'ab'))

    def test_min_max_length_edges(self):
        '''minLength 1 ve maxLength 3 dahildir: '' 'minLength', 'a' ve 'abc' gecerli, 'abcd' 'maxLength'.'''
        s = {'minLength': 1, 'maxLength': 3}
        self.assertEqual(_rules(_issues(s, '')), ['minLength'])
        self.assertTrue(_ok(s, 'a'))
        self.assertTrue(_ok(s, 'abc'))
        self.assertEqual(_rules(_issues(s, 'abcd')), ['maxLength'])

    def test_pattern_search_anywhere(self):
        '''pattern metnin herhangi bir yerinde aranir: 'abbc' icinde 'b+' bulunur; 'acd' 'pattern' sorunu.'''
        s = {'pattern': 'b+'}
        self.assertTrue(_ok(s, 'abbc'))
        self.assertEqual(_rules(_issues(s, 'acd')), ['pattern'])

    def test_issues_sorted(self):
        '''Sorunlar path, sonra schema_path'e gore artan metin sirasinda doner.'''
        i1 = _issues({'properties': {'b': {'type': 'integer'}, 'a': {'type': 'integer'}}},
                     {'b': 'x', 'a': 'y'})
        self.assertEqual([i.path for i in i1], ['/a', '/b'])
        i2 = _issues({'allOf': [{'type': 'integer'}], 'enum': [1]}, 'x')
        self.assertEqual([i.schema_path for i in i2], ['/allOf/0/type', '/enum'])

    def test_same_issue_once(self):
        '''Ayni path ve schema_path'li sorun sonuçta bir kez bulunur (iki allOf dali ayni $ref).'''
        s = {'$defs': {'s': {'type': 'integer'}},
             'allOf': [{'$ref': '#/$defs/s'}, {'$ref': '#/$defs/s'}]}
        issues = _issues(s, 'x')
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].schema_path, '/$defs/s/type')

    def test_allof_issues_added_directly(self):
        '''allOf icindeki sorunlar dogrudan eklenir: 1 icin tek 'minimum' sorunu, schema_path '/allOf/1/minimum'.'''
        issues = _issues({'allOf': [{'type': 'integer'}, {'minimum': 3}]}, 1)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].rule, 'minimum')
        self.assertEqual(issues[0].schema_path, '/allOf/1/minimum')

    def test_anyof_single_issue(self):
        '''anyOf hic dalla eslesmezse tek sorun ('anyOf', path '', schema_path '/anyOf'); ic sorunlar eklenmez.'''
        s = {'anyOf': [{'type': 'integer'}, {'type': 'boolean'}]}
        issues = _issues(s, 'x')
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].rule, 'anyOf')
        self.assertEqual(issues[0].path, '')
        self.assertEqual(issues[0].schema_path, '/anyOf')
        self.assertTrue(_ok(s, 1))
        self.assertTrue(_ok(s, True))

    def test_oneof_none_and_many(self):
        '''oneOf hic ya da birden cok dal eslesirse tek 'oneOf' sorunu; tam bir dal eslesirse gecerli.'''
        s1 = {'oneOf': [{'type': 'integer'}, {'type': 'boolean'}]}
        self.assertEqual(_rules(_issues(s1, 'x')), ['oneOf'])
        self.assertTrue(_ok(s1, 5))
        self.assertTrue(_ok(s1, True))
        s2 = {'oneOf': [{'type': 'integer'}, {'minimum': 0}]}
        self.assertEqual(_rules(_issues(s2, 5)), ['oneOf'])

    def test_not_single_issue(self):
        '''not eslesirse tek 'not' sorunu, schema_path '/not'; ic sorunlar eklenmez.'''
        s = {'not': {'type': 'string'}}
        issues = _issues(s, 'x')
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].rule, 'not')
        self.assertEqual(issues[0].schema_path, '/not')
        self.assertTrue(_ok(s, 1))

    def test_if_then_else_branches(self):
        '''if sorun uretmez; uyarsa then, uymazsa else sorunlari eklenir ('/then/required/0', '/else/required/0').'''
        s = {'if': {'properties': {'k': {'const': 'a'}}, 'required': ['k']},
             'then': {'required': ['x']}, 'else': {'required': ['y']}}
        i1 = _issues(s, {'k': 'a'})
        self.assertEqual([i.schema_path for i in i1], ['/then/required/0'])
        i2 = _issues(s, {'k': 'b'})
        self.assertEqual([i.schema_path for i in i2], ['/else/required/0'])
        self.assertEqual(_issues(s, {'k': 'a', 'x': 1}), [])
        self.assertEqual(_issues(s, {'k': 'b', 'y': 1}), [])

    def test_ref_schema_path_is_target(self):
        '''$ref ile gelen kuralin schema_path'i gidilen gercek yerdir: '/$defs/ad/type' (ref anahtari degil).'''
        s = {'$defs': {'ad': {'type': 'string'}}, 'properties': {'a': {'$ref': '#/$defs/ad'}}}
        issues = _issues(s, {'a': 1})
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].path, '/a')
        self.assertEqual(issues[0].rule, 'type')
        self.assertEqual(issues[0].schema_path, '/$defs/ad/type')

    def test_recursive_tree_deep_path(self):
        '''Ozyinelemeli agacta bozuk dugum tam yolda raporlanir: '/children/0/children/0/v', schema_path '/$defs/node/properties/v/type'.'''
        bad = {'v': 1, 'children': [{'v': 2, 'children': [{'v': 'x', 'children': []}]}]}
        issues = _issues(TREE, bad)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].path, '/children/0/children/0/v')
        self.assertEqual(issues[0].schema_path, '/$defs/node/properties/v/type')

    def test_deep_900_validation(self):
        '''900 duzey ic ice veri RecursionError olmadan dogrulanir; bozuk en derin yaprak tek sorun olarak bulunur.'''
        leaf = {'v': 'x', 'children': []}
        for _ in range(899):
            leaf = {'v': 1, 'children': [leaf]}
        issues = _issues(TREE, leaf)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].path, '/children/0' * 899 + '/v')
        good = {'v': 1, 'children': []}
        for _ in range(899):
            good = {'v': 1, 'children': [good]}
        self.assertTrue(_ok(TREE, good))

    def test_path_escapes_key(self):
        '''Yoldaki anahtar pointer kurali ile kacirilir: 'a/b' anahtari icin path '/a~1b'.'''
        issues = _issues({'properties': {'a/b': {'type': 'integer'}}}, {'a/b': 'x'})
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].path, '/a~1b')


class DefaultTests(unittest.TestCase):
    def test_default_added_for_missing(self):
        '''Eksik alana properties icindeki default yazilir: {} -> {'a': 1}.'''
        s = compile_schema({'properties': {'a': {'default': 1}}})
        self.assertEqual(apply_defaults(s, {}), {'a': 1})

    def test_existing_value_kept(self):
        '''Mevcut deger default ile degistirilmez: {'a': 5} -> {'a': 5}.'''
        s = compile_schema({'properties': {'a': {'default': 1}}})
        self.assertEqual(apply_defaults(s, {'a': 5}), {'a': 5})

    def test_default_applied_recursively(self):
        '''Eklenen degerin icine ayni islem uygulanir: {} -> {'o': {'x': 2}}.'''
        s = compile_schema({'properties': {'o': {'default': {}, 'properties': {'x': {'default': 2}}}}})
        self.assertEqual(apply_defaults(s, {}), {'o': {'x': 2}})

    def test_defaults_through_ref_allof_items_prefix(self):
        '''$ref, allOf, items ve prefixItems izlenir ve sonucu: {'p': {'z': 9}, 'q': {'w': 3}, 'arr': [{'k': 1}, {'k': 5}], 'pre': [{'m': 4}]}.'''
        s = {
            '$defs': {'d': {'properties': {'z': {'default': 9}}}},
            'properties': {
                'p': {'$ref': '#/$defs/d'},
                'q': {'allOf': [{'properties': {'w': {'default': 3}}}]},
                'arr': {'items': {'properties': {'k': {'default': 1}}}},
                'pre': {'prefixItems': [{'properties': {'m': {'default': 4}}}]},
            },
        }
        value = {'p': {}, 'q': {}, 'arr': [{}, {'k': 5}], 'pre': [{}]}
        expected = {'p': {'z': 9}, 'q': {'w': 3}, 'arr': [{'k': 1}, {'k': 5}], 'pre': [{'m': 4}]}
        self.assertEqual(apply_defaults(compile_schema(s), value), expected)

    def test_defaults_not_followed_through_anyof_oneof_not_if(self):
        '''anyOf, oneOf, not ve if/then/else icindeki default'lar uygulanmaz: sonuc {}.'''
        s = {
            'anyOf': [{'properties': {'x': {'default': 1}}}],
            'oneOf': [{'properties': {'y': {'default': 2}}}],
            'not': {'properties': {'z': {'default': 3}}},
            'if': {},
            'then': {'properties': {'t': {'default': 4}}},
            'else': {'properties': {'e': {'default': 5}}},
        }
        self.assertEqual(apply_defaults(compile_schema(s), {}), {})

    def test_property_default_priority(self):
        '''Bir alanin birden cok default'u: own properties, sonra $ref, sonra allOf. Sirasiyla 'own', 'ref', 'all'.'''
        defs = {'d': {'properties': {'a': {'default': 'ref'}}}}
        allof = [{'properties': {'a': {'default': 'all'}}}]
        s1 = {'$defs': defs, 'properties': {'a': {'default': 'own'}},
              '$ref': '#/$defs/d', 'allOf': allof}
        s2 = {'$defs': defs, 'properties': {'a': {'type': 'string'}},
              '$ref': '#/$defs/d', 'allOf': allof}
        s3 = {'allOf': allof}
        self.assertEqual(apply_defaults(compile_schema(s1), {}), {'a': 'own'})
        self.assertEqual(apply_defaults(compile_schema(s2), {}), {'a': 'ref'})
        self.assertEqual(apply_defaults(compile_schema(s3), {}), {'a': 'all'})

    def test_default_objects_not_shared(self):
        '''Sema default nesnesi sonuca paylasilmaz: sonucu degistirmek sonraki cagriyi ve semayi etkilemez.'''
        d = {'x': [1]}
        s = compile_schema({'properties': {'a': {'default': d}}})
        out = apply_defaults(s, {})
        out['a']['x'].append(2)
        out2 = apply_defaults(s, {})
        self.assertEqual(out2, {'a': {'x': [1]}})
        self.assertEqual(d, {'x': [1]})

    def test_input_value_not_changed(self):
        '''Verilen deger degismez; sonuc yeni bir nesnedir ve eklenen defaultlarla doner.'''
        inp = {'b': {}}
        s = compile_schema({'properties': {'b': {'properties': {'c': {'default': 1}}},
                                           'a': {'default': 2}}})
        out = apply_defaults(s, inp)
        self.assertEqual(inp, {'b': {}})
        self.assertEqual(out, {'a': 2, 'b': {'c': 1}})
        self.assertIsNot(out, inp)

    def test_apply_defaults_900_levels(self):
        '''900 duzey veri, ozyinelemeli semayla RecursionError olmadan doldurulur: her dugumde v = 0.'''
        s = compile_schema({
            '$defs': {'n': {'type': 'object', 'properties': {
                'v': {'type': 'integer', 'default': 0},
                'children': {'type': 'array', 'items': {'$ref': '#/$defs/n'}}}}},
            '$ref': '#/$defs/n',
        })
        leaf = {'children': []}
        for _ in range(899):
            leaf = {'children': [leaf]}
        top = apply_defaults(s, leaf)
        node = top
        for _ in range(899):
            self.assertEqual(node['v'], 0)
            node = node['children'][0]
        self.assertEqual(node['v'], 0)
