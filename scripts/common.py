"""Shared SQL used by several build steps."""

COMPLETENESS_SQL = """
UPDATE species SET completeness_score = round((
      (venom_status <> 'unknown') + (venom_verified = 1)
    + EXISTS(SELECT 1 FROM vernacular_names v WHERE v.species_id = species.id AND v.lang = 'en')
    + EXISTS(SELECT 1 FROM vernacular_names v JOIN languages l ON l.code = v.lang
             WHERE v.species_id = species.id AND l.is_indian = 1)
    + EXISTS(SELECT 1 FROM species_countries c WHERE c.species_id = species.id)
    + (max_length_cm IS NOT NULL) + (pattern IS NOT NULL) + (key_features IS NOT NULL)
    + (activity IS NOT NULL) + (lifestyle IS NOT NULL) + (habitats IS NOT NULL) + (diet IS NOT NULL)
    + (reproduction IS NOT NULL) + (elevation_max_m IS NOT NULL)
) / 14.0, 2)
"""

PREFERRED_SQL = [
    "UPDATE vernacular_names SET is_preferred = 0",
    """UPDATE vernacular_names SET is_preferred = 1 WHERE id IN (
         SELECT (SELECT v2.id FROM vernacular_names v2 WHERE v2.species_id = v.species_id AND v2.lang = v.lang
                 ORDER BY v2.verified DESC, (v2.source = 'facts') DESC, v2.id LIMIT 1)
         FROM vernacular_names v GROUP BY v.species_id, v.lang)""",
]
