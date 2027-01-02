# Changelog

## [0.11.1](https://github.com/lu-pl/kipferl/compare/v0.11.0...v0.11.1) (2027-01-02)


### Documentation

* **mkdocs:** change slogan on the docs landing page ([08f8f5e](https://github.com/lu-pl/kipferl/commit/08f8f5ed73933969921b260e8400adcb4716dcc0))
* **readme:** simplify readme and example ([6b76e2a](https://github.com/lu-pl/kipferl/commit/6b76e2ac839c5fa7718829fe4d791dec74ddbc9d))

## [0.11.0](https://github.com/lu-pl/graphty/compare/v0.10.0...v0.11.0) (2026-12-31)


### ⚠ BREAKING CHANGES

* the package is now named and imported as kipferl.

### Features

* rename package to kipferl ([4560cb4](https://github.com/lu-pl/graphty/commit/4560cb426407167a5d4c3ef92fec9536b704c1b7))


### Bug Fixes

* **ci:** set release-please package-name to kipferl ([49d335b](https://github.com/lu-pl/graphty/commit/49d335b7f5b91248c29201c562534e89d1fff6a0))


### Documentation

* describe kipferl without graph terminology ([0032811](https://github.com/lu-pl/graphty/commit/00328111f2b683c8b01b789285e53d9ade2b4f20))

## [0.10.0](https://github.com/lu-pl/kipferl/compare/v0.9.0...v0.10.0) (2026-12-31)


### Features

* **planner:** add support for model fields sharing a binding ([830d67e](https://github.com/lu-pl/kipferl/commit/830d67ed135aecd339180dcf1b9934a8fdaa0e1a))
* **planner:** implement unsatisfiable models check at planning time ([fb161c8](https://github.com/lu-pl/kipferl/commit/fb161c850afdc3894c5b86a57b1dd195e62e0208))


### Bug Fixes

* **aggregation:** maintain first-occurrence order in Collect ([f91f77b](https://github.com/lu-pl/kipferl/commit/f91f77b86e49e2f64a6ad41949caa88ed7bf465a))
* **planner:** add unprojected AliasMap for structured field aliasing ([4990739](https://github.com/lu-pl/kipferl/commit/4990739a2665e159e14de2afb762cbffdbde1138))
* **planner:** use dealiased field name for all planner code paths ([8e34f50](https://github.com/lu-pl/kipferl/commit/8e34f50226ca72ab656299b6087b5bb8b6d6c2bb))

## [0.9.0](https://github.com/lu-pl/kipferl/compare/v0.8.0...v0.9.0) (2026-11-30)


### ⚠ BREAKING CHANGES

* **alias_map:** forward unresolvable alias to Pydantic level

### Features

* **model_info:** implement early failure for unresolvable group_by ([3a013a5](https://github.com/lu-pl/kipferl/commit/3a013a5be200ecaf2c098e2a4464474993a1457b))


### Bug Fixes

* **alias_map:** append `field_name` in alias resolution order ([6eb2d5f](https://github.com/lu-pl/kipferl/commit/6eb2d5fdd26835bdf0a5f5f694e5f3653d379353))
* **alias_map:** forward first alias for unresolvable alias choices ([eaf026b](https://github.com/lu-pl/kipferl/commit/eaf026bd8d3380f0eaeb5ddb5f278a4653e704c1))
* **alias_map:** forward unresolvable alias to Pydantic level ([0293ead](https://github.com/lu-pl/kipferl/commit/0293eadde9e6ceebdd20d16b9acdce986bdc44cd))
* **exceptions:** use `__str__` in parametrized custom exceptions ([651f29b](https://github.com/lu-pl/kipferl/commit/651f29b46c115c1c96821f846cbd7c265028ee3f))
* **planner:** handle default values in scalar aggregation ([f3f365e](https://github.com/lu-pl/kipferl/commit/f3f365e605b3e68557a1d12db5a5c98a34c04374))
* **planner:** implement support for default values in unions ([56ac2ac](https://github.com/lu-pl/kipferl/commit/56ac2acaf775c8d8248366d994ea7349a33fe0c1))
* **types:** make `graphty.ConfigDict.group_by` NotRequired ([d12317b](https://github.com/lu-pl/kipferl/commit/d12317b5b612414009093fa939f93ddcbaf302ac))


### Documentation

* **mkdocs:** add mkdocs static page ([8cebef7](https://github.com/lu-pl/kipferl/commit/8cebef7aa8dc318aff29cd1db63c833b6d4c524b))
* **mkdocs:** remove `AliasResolutionError` from the API docs ([544e89d](https://github.com/lu-pl/kipferl/commit/544e89d4a4060b33932d01c4856e4770577d4761))
* **readme:** add docs page badge and links ([5100cec](https://github.com/lu-pl/kipferl/commit/5100cec3f96bc1cfb188f1e7ffed744750f04a74))

## [0.8.0](https://github.com/lu-pl/kipferl/compare/v0.7.1...v0.8.0) (2026-10-08)


### Features

* **materializer:** expose pipeline steps and remove caching ([3fb4053](https://github.com/lu-pl/kipferl/commit/3fb405330d594c7fd687a0604058368708a1c487))


### Bug Fixes

* **logging:** guard materializer logging when debug is disabled ([e93dae3](https://github.com/lu-pl/kipferl/commit/e93dae3c60336c430418acc180da3c3691e14178))

## [0.7.1](https://github.com/lu-pl/kipferl/compare/v0.7.0...v0.7.1) (2026-10-07)


### Bug Fixes

* disengage planner for non-matching fields and empty exprs ([da78109](https://github.com/lu-pl/kipferl/commit/da7810973066358ff280db1eda9a2363328590c0))

## [0.7.0](https://github.com/lu-pl/kipferl/compare/v0.6.0...v0.7.0) (2026-09-23)


### ⚠ BREAKING CHANGES

* implement extensible aggregation protocol

### Features

* **exceptions:** capture exception args as instance attributes ([9b75b96](https://github.com/lu-pl/kipferl/commit/9b75b963e105481a187daf0a8bd392c493efa16e))
* implement extensible aggregation protocol ([1bd8fed](https://github.com/lu-pl/kipferl/commit/1bd8fed0eef739d510ea9405bee6b11549477811))
* implement planner disengagement for Opaque-annotated fields ([23c2a12](https://github.com/lu-pl/kipferl/commit/23c2a12c7f73800e434b178b33c5999a5e8326c0))


### Bug Fixes

* **planner:** handle empty data in LazyFramePlanner correctly ([9894be1](https://github.com/lu-pl/kipferl/commit/9894be19e58c1f8176b9544554840fb3165b0ca0))


### Documentation

* **types:** add type annotations to LazyFramePlanner ([345a942](https://github.com/lu-pl/kipferl/commit/345a942d5f328d2930324245ffb4bfd97f3ab618))

## 0.1.0 (2026-09-17)


### ⚠ BREAKING CHANGES

* use custom AliasResolutionError
* raise NotImplementedError for unsupported aliasing options

### Features

* add ModelInfo and ModelInfoRegistry classes ([e6da474](https://github.com/lu-pl/kipferl/commit/e6da47494812d74c8b3c61c7bc29e4295081ac2d))
* add StructuredMessage log message class ([75439b4](https://github.com/lu-pl/kipferl/commit/75439b4815bdb19eaa8a4bd0f173f44a00596d73))
* check grouping key against model projection ([d79c5c7](https://github.com/lu-pl/kipferl/commit/d79c5c7c9e5d0935d0d0cbf714545b1b36f586fa))
* defer schema collection in LazyFramePlanner ([7a8ff99](https://github.com/lu-pl/kipferl/commit/7a8ff994efcae84e726343b2867cbc53a96aa02e))
* expose ConfigDict and Agg as public graphty symbols ([3ad5d2b](https://github.com/lu-pl/kipferl/commit/3ad5d2b3fdf0f8293c9f267a499ef8c69851e2d5))
* expose ModelMaterializer as library-public symbol ([1b82388](https://github.com/lu-pl/kipferl/commit/1b82388831a48aff71e124ff45e96c2c4ac4abc9))
* implement alias feature ([c4e7f40](https://github.com/lu-pl/kipferl/commit/c4e7f408aaf8566d06480e83a7aa5b1655320073))
* implement AliasMap utility ([2397e1a](https://github.com/lu-pl/kipferl/commit/2397e1a85e56ac0f927898ef02ca03f386019014))
* implement model-based column projection ([d9a3d8c](https://github.com/lu-pl/kipferl/commit/d9a3d8cddb503b6c71e6bcfb603f6eeb41c715b2))
* implement model-based projection for ModelUnionDispatch ([e38660e](https://github.com/lu-pl/kipferl/commit/e38660eec7dc260189744c71565eea0cda19ac0a))
* implement ModelMaterializer ([360d2ca](https://github.com/lu-pl/kipferl/commit/360d2ca2744ada4789cc30aec850b5b9912e146d))
* implement nested tagged union resolution ([bc44f8d](https://github.com/lu-pl/kipferl/commit/bc44f8d4c019162acc26ffdd80f8d2a4a434fe7f))
* introduce customs exceptions ([bd0994a](https://github.com/lu-pl/kipferl/commit/bd0994a3d4f81e7addb738cb40dea7a27f573c58))
* make projection argument in AliasMap optional ([475146c](https://github.com/lu-pl/kipferl/commit/475146ca8869d1c890996a3227138198c1ff4cff))
* raise NotImplementedError for unsupported aliasing options ([9de8ba4](https://github.com/lu-pl/kipferl/commit/9de8ba45c9fab494d9daf8e979d22d68c9be3277))
* unify parametrized list code path in Exprs ([8464d3c](https://github.com/lu-pl/kipferl/commit/8464d3c4cf4429d6b66f27bb9ffb1dfe9c4e3e87))
* use custom AliasResolutionError ([493aa54](https://github.com/lu-pl/kipferl/commit/493aa54a0d4e2c426621e7e1667b4397cb9c25ce))
* use Polars streaming engine for dataframe collection ([8766041](https://github.com/lu-pl/kipferl/commit/8766041916ac235d3c9fcab4145ce6aa5371a94f))


### Bug Fixes

* add guard for empty self.model_members ([c743fa1](https://github.com/lu-pl/kipferl/commit/c743fa183f40d4f5c625fbf7a27caca1ac30f862))
* add model union check to is_pydantic_model_union_static_type ([b4b68a0](https://github.com/lu-pl/kipferl/commit/b4b68a0c114951c7689192e268e8659cd05e296a))
* correct exclude values in toplevel base cols computation ([0af0155](https://github.com/lu-pl/kipferl/commit/0af01553b57980882bc976862fe53a2785b07675))
* drop top-level grouping key if not in model_projection ([6bd5901](https://github.com/lu-pl/kipferl/commit/6bd5901c53d3d9cfd6366e6ea87cc227102253b1))
* filter base cols for grouped models in LazyFramePlanner ([91c783e](https://github.com/lu-pl/kipferl/commit/91c783e8bbd3c9b613b8d005c61ec5ab5e042324))
* filter toplevel base cols correctly ([7571940](https://github.com/lu-pl/kipferl/commit/75719404d49c14b1cf6399b1ee20b5a02cc6d44b))
* handle aggregated union models correctly in Exprs ([5c3d6f4](https://github.com/lu-pl/kipferl/commit/5c3d6f468eddb47ad8d10e9fdc9d960f351f31a6))
* handle empty models correctly ([d1731c6](https://github.com/lu-pl/kipferl/commit/d1731c6027d61aa044bfd0b97cbdd129ccc543d0))
* pattern match single model union case ([d50ad25](https://github.com/lu-pl/kipferl/commit/d50ad255ff5a34d865c7bdb54749bf80b1889416))
* skip union type forms in callable discriminator tag mapping ([56888ae](https://github.com/lu-pl/kipferl/commit/56888aebda7ff43e2fe2ba5b9e0f25f1e4aeb83b))


### Documentation

* add basic installation info ([015065e](https://github.com/lu-pl/kipferl/commit/015065e0f7b9cb75e8e6c6d75712cd6aa5c3d837))
* add comment to ModelUnionDispatch calls in LazyFramePlanner ([f58ea20](https://github.com/lu-pl/kipferl/commit/f58ea201b982554da99d6008369db7fb6ad26a30))
* add intro to README ([5cf1f3c](https://github.com/lu-pl/kipferl/commit/5cf1f3c4f589fc677389eeac631c3c3a2c05d8b3))
* add PyPI link ([34ab4d0](https://github.com/lu-pl/kipferl/commit/34ab4d0e8acf710147d2d46b05a5bc09429b2d76))
* add ruff and uv badges ([6acfff2](https://github.com/lu-pl/kipferl/commit/6acfff2359beb97c21de91596d130e4f88a8110b))
* add tests and coverage badge ([912d8a0](https://github.com/lu-pl/kipferl/commit/912d8a06377a4f829ed94ae57779e5d069d87321))
* **readme:** add info about models as DataFrame operation specs ([2b5ab10](https://github.com/lu-pl/kipferl/commit/2b5ab1034c3a9e24cc3058075abd52c062330818))
* **readme:** add section about graphty's core idea to the readme ([ab2e850](https://github.com/lu-pl/kipferl/commit/ab2e850ece60d7e9d92f1212e6f5a8e5aab550e5))
* simplify README ([edbd3c9](https://github.com/lu-pl/kipferl/commit/edbd3c978be0670eb1e01b98f38c2f755b928831))
* update readme ([f4c4f42](https://github.com/lu-pl/kipferl/commit/f4c4f429b0f9ee56116bdf91e87db151d9c366ef))
