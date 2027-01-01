import unittest
from shoot_scheduler import Scene, schedule


def sc(sid, hours=1.0, actors=('A',), location='L', tod='day', outdoor=False):
    return Scene(sid, hours, frozenset(actors), location, tod, outdoor)


def run(scenes, actor_days=None, location_days=None, limit=100.0, days=None, bad=None):
    if days is None:
        days = [(1, 'day'), (2, 'day'), (3, 'day')]
    if bad is None:
        bad = set()
    all_days = set(d for d, _ in days)
    if actor_days is None:
        actor_days = {}
        for s in scenes:
            for a in s.actors:
                actor_days[a] = set(all_days)
    if location_days is None:
        location_days = {}
        for s in scenes:
            location_days[s.location] = set(all_days)
    return schedule(scenes, actor_days, location_days, limit, days, bad)


class SceneTests(unittest.TestCase):
    def test_scene_attributes(self):
        """Scene('s1', 2.0, frozenset({'Ayşe'}), 'Kafe', 'day', False): id 's1', hours 2.0, actors {'Ayşe'}, location 'Kafe', time_of_day 'day', outdoor False."""
        s = Scene('s1', 2.0, frozenset({'Ayşe'}), 'Kafe', 'day', False)
        self.assertEqual(s.id, 's1')
        self.assertEqual(s.hours, 2.0)
        self.assertEqual(set(s.actors), {'Ayşe'})
        self.assertEqual(s.location, 'Kafe')
        self.assertEqual(s.time_of_day, 'day')
        self.assertEqual(s.outdoor, False)

    def test_scene_zero_hours_rejected(self):
        """hours değeri 0 olduğunda ValueError fırlatılmalı (hours 0'dan büyük olmalı)."""
        with self.assertRaises(ValueError):
            sc('s1', hours=0)

    def test_scene_negative_hours_rejected(self):
        """hours negatif olduğunda ValueError fırlatılmalı."""
        with self.assertRaises(ValueError):
            sc('s1', hours=-1.0)

    def test_scene_tiny_positive_hours_accepted(self):
        """hours 0'dan büyük küçük bir değer (0.01) kabul edilmeli ve sahne yerleştirilebilmeli."""
        plan, unplaced = run([sc('s1', hours=0.01)])
        self.assertEqual(plan, {1: ['s1']})
        self.assertEqual(unplaced, [])

    def test_scene_invalid_time_of_day_rejected(self):
        """time_of_day 'day' veya 'night' dışındaysa ValueError fırlatılmalı."""
        with self.assertRaises(ValueError):
            sc('s1', tod='evening')


class ValidationTests(unittest.TestCase):
    def test_limit_zero_rejected(self):
        """day_limit_hours 0 olduğunda ValueError fırlatılmalı."""
        with self.assertRaises(ValueError):
            run([sc('s1')], limit=0)

    def test_limit_negative_rejected(self):
        """day_limit_hours negatif olduğunda ValueError fırlatılmalı."""
        with self.assertRaises(ValueError):
            run([sc('s1')], limit=-2.0)

    def test_invalid_day_slot_rejected(self):
        """days içindeki bir slot 'day' veya 'night' dışındaysa ValueError fırlatılmalı."""
        with self.assertRaises(ValueError):
            run([sc('s1')], days=[(1, 'evening')])


class PlacementTests(unittest.TestCase):
    def test_single_scene_placed(self):
        """Uygun tek bir sahne uygun güne yerleştirilmeli: plan {1: ['s1']}, unplaced []."""
        plan, unplaced = run([sc('s1')])
        self.assertEqual(plan, {1: ['s1']})
        self.assertEqual(unplaced, [])

    def test_every_placeable_scene_placed_exactly_once(self):
        """Yerleştirilebilen her sahne planda tam bir kez yer almalı; üç sahnenin üçü de yerleşmeli."""
        scenes = [sc('s1', hours=1.0), sc('s2', hours=1.0), sc('s3', hours=1.0)]
        plan, unplaced = run(scenes, limit=100.0)
        ids = [i for lst in plan.values() for i in lst]
        self.assertEqual(sorted(ids), ['s1', 's2', 's3'])
        self.assertEqual(unplaced, [])

    def test_actor_unavailable_scene_unplaced(self):
        """Sahnenin oyuncularından biri hiçbir günde uygun değilse sahne unplaced listesinde olmalı."""
        scenes = [sc('s1', actors=('A', 'B'))]
        plan, unplaced = run(scenes, actor_days={'A': {1}, 'B': {2}}, location_days={'L': {1, 2}}, days=[(1, 'day'), (2, 'day')])
        self.assertEqual(plan, {})
        self.assertEqual(unplaced, ['s1'])

    def test_scene_on_day_all_actors_available(self):
        """Sahne yalnızca tüm oyuncuların birlikte uygun olduğu güne yerleşmeli (A {1,2}, B {2} -> gün 2)."""
        scenes = [sc('s1', actors=('A', 'B'))]
        plan, unplaced = run(scenes, actor_days={'A': {1, 2}, 'B': {2}}, location_days={'L': {1, 2}}, days=[(1, 'day'), (2, 'day')])
        self.assertEqual(plan, {2: ['s1']})
        self.assertEqual(unplaced, [])

    def test_location_unavailable_scene_unplaced(self):
        """Mekân hiçbir günde uygun değilse sahne yerleştirilmemeli ve unplaced listesinde olmalı."""
        plan, unplaced = run([sc('s1', location='Kafe')], location_days={'Kafe': set()})
        self.assertEqual(plan, {})
        self.assertEqual(unplaced, ['s1'])

    def test_location_limits_day(self):
        """Sahne yalnızca mekânın uygun olduğu güne yerleşmeli (mekân yalnız gün 3)."""
        plan, unplaced = run([sc('s1', location='Kafe')], location_days={'Kafe': {3}})
        self.assertEqual(plan, {3: ['s1']})
        self.assertEqual(unplaced, [])

    def test_day_scene_only_on_day_slot(self):
        """Gündüz sahnesi yalnızca 'day' slotlu güne yerleşmeli (gün 1 gece, gün 2 gündüz -> gün 2)."""
        plan, unplaced = run([sc('s1', tod='day')], days=[(1, 'night'), (2, 'day')], location_days={'L': {1, 2}}, actor_days={'A': {1, 2}})
        self.assertEqual(plan, {2: ['s1']})
        self.assertEqual(unplaced, [])

    def test_night_scene_only_on_night_slot(self):
        """Gece sahnesi yalnızca 'night' slotlu güne yerleşmeli (gün 1 gündüz, gün 2 gece -> gün 2)."""
        plan, unplaced = run([sc('s1', tod='night')], days=[(1, 'day'), (2, 'night')], location_days={'L': {1, 2}}, actor_days={'A': {1, 2}})
        self.assertEqual(plan, {2: ['s1']})
        self.assertEqual(unplaced, [])

    def test_scene_without_matching_slot_unplaced(self):
        """Gece sahnesi için gece slotu yoksa sahne unplaced listesinde olmalı."""
        plan, unplaced = run([sc('s1', tod='night')], days=[(1, 'day'), (2, 'day')])
        self.assertEqual(plan, {})
        self.assertEqual(unplaced, ['s1'])

    def test_plan_keeps_only_days_with_scenes(self):
        """Plan yalnızca en az bir sahnesi olan günleri içermeli (yalnız gün 3 kullanılır)."""
        plan, unplaced = run([sc('s1', actors=('A',))], actor_days={'A': {3}}, location_days={'L': {1, 2, 3}})
        self.assertEqual(set(plan.keys()), {3})

    def test_empty_scene_list(self):
        """Boş sahne listesinde plan boş sözlük, unplaced boş liste olmalı."""
        plan, unplaced = run([])
        self.assertEqual(plan, {})
        self.assertEqual(unplaced, [])

    def test_unplaced_lists_only_impossible_scene(self):
        """Yerleşemeyen sahnenin kimliği unplaced listesinde, yerleşen sahne planda olmalı."""
        scenes = [sc('ok'), sc('bad', actors=('Z',))]
        plan, unplaced = run(scenes, actor_days={'A': {1, 2, 3}, 'Z': set()}, location_days={'L': {1, 2, 3}})
        self.assertEqual(unplaced, ['bad'])
        ids = [i for lst in plan.values() for i in lst]
        self.assertEqual(ids, ['ok'])


class DayLimitTests(unittest.TestCase):
    def test_sum_equal_to_limit_allowed(self):
        """days=[(1,'day')] (liste (gün, slot) demetleri), limit 8.0, s1 ve s2 4'er saat: ikisi de gün 1'de, unplaced []."""
        scenes = [sc('s1', hours=4.0), sc('s2', hours=4.0)]
        plan, unplaced = run(scenes, limit=8.0, days=[(1, 'day')], actor_days={'A': {1}}, location_days={'L': {1}})
        self.assertEqual(sorted(plan[1]), ['s1', 's2'])
        self.assertEqual(unplaced, [])

    def test_sum_above_limit_rejected(self):
        """days=[(1,'day')], limit 7.0, s1 ve s2 4'er saat (toplam 8 > 7): iki sahneden tam biri plana girmeli, diğeri unplaced listesinde olmalı."""
        scenes = [sc('s1', hours=4.0), sc('s2', hours=4.0)]
        plan, unplaced = run(scenes, limit=7.0, days=[(1, 'day')], actor_days={'A': {1}}, location_days={'L': {1}})
        self.assertEqual(len(unplaced), 1)
        self.assertEqual(sum(len(v) for v in plan.values()), 1)

    def test_single_scene_longer_than_limit_unplaced(self):
        """schedule([s1 (9 saat)], limit 8.0, days=[(1,'day'),(2,'day'),(3,'day')], bad_weather_days=set()): plan {}, unplaced ['s1'] (9 > 8)."""
        plan, unplaced = run([sc('s1', hours=9.0)], limit=8.0)
        self.assertEqual(plan, {})
        self.assertEqual(unplaced, ['s1'])


class BadWeatherTests(unittest.TestCase):
    def test_outdoor_moved_to_next_free_day(self):
        """days=[(3,'day'),(4,'day'),(5,'day')] (liste (gün, slot) demetleri), bad_weather_days={3}; dış sahne için A ve L 3,5'te uygun, 4 uygun değil: plan {5: ['s1']}, unplaced []."""
        plan, unplaced = run([sc('s1', outdoor=True)], actor_days={'A': {3, 5}}, location_days={'L': {3, 5}}, days=[(3, 'day'), (4, 'day'), (5, 'day')], bad={3})
        self.assertEqual(plan, {5: ['s1']})
        self.assertEqual(unplaced, [])

    def test_bad_weather_day_skipped_when_later_one_is_bad(self):
        """days=[(3,'day'),(4,'day'),(5,'day')] (liste (gün, slot) demetleri), bad_weather_days={3,4}; dış sahne A ve L 3,4,5'te uygun: plan {5: ['s1']} (4 de bozuk, atlanır), unplaced []."""
        plan, unplaced = run([sc('s1', outdoor=True)], actor_days={'A': {3, 4, 5}}, location_days={'L': {3, 4, 5}}, days=[(3, 'day'), (4, 'day'), (5, 'day')], bad={3, 4})
        self.assertEqual(plan, {5: ['s1']})
        self.assertEqual(unplaced, [])

    def test_outdoor_moves_to_earliest_later_free_day(self):
        """days=[(3,'day'),(4,'day'),(5,'day')] (liste (gün, slot) demetleri), bad_weather_days={3}; dış sahne A ve L 3,4,5'te uygun: plan {4: ['s1']}, unplaced []."""
        plan, unplaced = run([sc('s1', outdoor=True)], actor_days={'A': {3, 4, 5}}, location_days={'L': {3, 4, 5}}, days=[(3, 'day'), (4, 'day'), (5, 'day')], bad={3})
        self.assertEqual(plan, {4: ['s1']})
        self.assertEqual(unplaced, [])

    def test_indoor_scene_not_moved_by_weather(self):
        """days=[(3,'day'),(5,'day')] (liste (gün, slot) demetleri), bad_weather_days={3}; iç mekân sahnesi A ve L 3,5'te uygun: plan {3: ['s1']}, unplaced []."""
        plan, unplaced = run([sc('s1', outdoor=False)], actor_days={'A': {3, 5}}, location_days={'L': {3, 5}}, days=[(3, 'day'), (5, 'day')], bad={3})
        self.assertEqual(plan, {3: ['s1']})
        self.assertEqual(unplaced, [])

    def test_outdoor_on_non_bad_day_not_moved(self):
        """days=[(3,'day'),(5,'day')] (liste (gün, slot) demetleri), bad_weather_days={4}; dış sahne A ve L 3,5'te uygun: plan {3: ['s1']}, unplaced []."""
        plan, unplaced = run([sc('s1', outdoor=True)], actor_days={'A': {3, 5}}, location_days={'L': {3, 5}}, days=[(3, 'day'), (5, 'day')], bad={4})
        self.assertEqual(plan, {3: ['s1']})
        self.assertEqual(unplaced, [])

    def test_outdoor_without_later_free_day_unplaced(self):
        """days=[(3,'day')] (liste (gün, slot) demetleri), bad_weather_days={3}; dış sahne yalnız gün 3'te uygun (bozuk): plan {}, unplaced ['s1']."""
        plan, unplaced = run([sc('s1', outdoor=True)], actor_days={'A': {3}}, location_days={'L': {3}}, days=[(3, 'day')], bad={3})
        self.assertEqual(plan, {})
        self.assertEqual(unplaced, ['s1'])


class ObjectiveTests(unittest.TestCase):
    def test_actor_works_fewest_days(self):
        """days=[(1,'day'),(2,'day'),(3,'day')] (liste (gün, slot) demetleri), limit 8.0; s1, s2 2'şer saat, aynı oyuncu A (1,2,3 uygun): plan tek gün içermeli, unplaced []."""
        scenes = [sc('s1', hours=2.0, actors=('A',)), sc('s2', hours=2.0, actors=('A',))]
        plan, unplaced = run(scenes, limit=8.0, actor_days={'A': {1, 2, 3}}, location_days={'L': {1, 2, 3}})
        self.assertEqual(len(plan), 1)
        self.assertEqual(unplaced, [])

    def test_total_actor_days_over_all_actors_minimized(self):
        """Tüm oyuncuların çalışma günleri toplamı en aza indirilmeli: s1{A,B}, s2{A}, s3{B} tek günde toplanmalı."""
        scenes = [sc('s1', actors=('A', 'B')), sc('s2', actors=('A',)), sc('s3', actors=('B',))]
        plan, unplaced = run(scenes, limit=100.0, actor_days={'A': {1, 2}, 'B': {1, 2}}, location_days={'L': {1, 2}}, days=[(1, 'day'), (2, 'day')])
        self.assertEqual(len(plan), 1)
        self.assertEqual(unplaced, [])

    def test_most_scenes_placed_before_fewest_actor_days(self):
        """En çok sahne yerleştirmek, oyuncu gün sayısını azaltmaktan önce gelmeli: x (A, gün 1), y (A, gün 1-2), limit 1 saat."""
        scenes = [sc('x', hours=1.0, actors=('A',)), sc('y', hours=1.0, actors=('A',))]
        plan, unplaced = run(scenes, limit=1.0, days=[(1, 'day'), (2, 'day')], actor_days={'A': {1, 2}}, location_days={'L': {1, 2}})
        self.assertEqual(plan, {1: ['x'], 2: ['y']})
        self.assertEqual(unplaced, [])


if __name__ == '__main__':
    unittest.main()
