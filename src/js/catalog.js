// src/js/catalog.js - Catálogo unificado com resolução por ID e canonicalName

(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.D1Catalog = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  function canonicalName(value) {
    return String(value || '')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '');
  }

  function slugify(value) {
    return String(value || '')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .toLowerCase()
      .trim()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-+|-+$/g, '');
  }

  class CatalogRegistry {
    constructor() {
      this.spellsById = new Map();
      this.spellsByCanonical = new Map();
      this.itemsById = new Map();
      this.itemsByCanonical = new Map();
      this.speciesById = new Map();
      this.speciesByCanonical = new Map();
      this.classesById = new Map();
      this.classesByCanonical = new Map();
      this.subclassesById = new Map();
      this.backgroundsById = new Map();
      this.backgroundsByCanonical = new Map();
      this.featsById = new Map();
      this.featsByCanonical = new Map();
      this.weaponMasteriesById = new Map();
      this.conditionsById = new Map();
      this.ruleset2024 = null;
    }

    init({ spells = [], items = [], monsters = [], racasClasses = {}, ruleset2024 = {} } = {}) {
      this.ruleset2024 = ruleset2024 || {};

      // 1. Spells
      (spells || []).forEach(spell => {
        const id = spell.id || `spell-${slugify(spell.name || spell.nome)}`;
        const cname = spell.canonicalName || canonicalName(spell.name || spell.nome);
        const card = { ...spell, id, canonicalName: cname, kind: 'magia' };
        this.spellsById.set(id, card);
        if (!this.spellsByCanonical.has(cname)) {
          this.spellsByCanonical.set(cname, card);
        }
      });

      // 2. Items
      (items || []).forEach(item => {
        const id = item.id || `item-${slugify(item.nome || item.name)}`;
        const cname = canonicalName(item.nome || item.name);
        const card = { ...item, id, canonicalName: cname, kind: 'item' };
        this.itemsById.set(id, card);
        if (!this.itemsByCanonical.has(cname)) {
          this.itemsByCanonical.set(cname, card);
        }
      });

      // 3. 2024 Species
      (ruleset2024.species || []).forEach(sp => {
        const id = sp.id || `species-${slugify(sp.name)}`;
        const cname = canonicalName(sp.name);
        const card = { ...sp, id, canonicalName: cname, kind: 'especie' };
        this.speciesById.set(id, card);
        this.speciesByCanonical.set(cname, card);
      });

      // 4. 2024 Backgrounds
      (ruleset2024.backgrounds || []).forEach(bg => {
        const id = bg.id || `bg-${slugify(bg.name)}`;
        const cname = canonicalName(bg.name);
        const card = { ...bg, id, canonicalName: cname, kind: 'antecedente' };
        this.backgroundsById.set(id, card);
        this.backgroundsByCanonical.set(cname, card);
      });

      // 5. 2024 Classes & Subclasses
      (ruleset2024.classes || []).forEach(cls => {
        const id = cls.id || `classe-${slugify(cls.name)}`;
        const cname = canonicalName(cls.name);
        const card = { ...cls, id, canonicalName: cname, kind: 'classe' };
        this.classesById.set(id, card);
        this.classesByCanonical.set(cname, card);

        (cls.subclasses || []).forEach(sc => {
          const scid = sc.id || `subclass-${slugify(sc.name)}`;
          const scCard = { ...sc, id: scid, canonicalName: canonicalName(sc.name), parentClassId: id, kind: 'subclasse' };
          this.subclassesById.set(scid, scCard);
        });
      });

      // 6. 2024 Feats
      (ruleset2024.feats || []).forEach(feat => {
        const id = feat.id || `feat-${slugify(feat.name)}`;
        const cname = canonicalName(feat.name);
        const card = { ...feat, id, canonicalName: cname, kind: 'talento' };
        this.featsById.set(id, card);
        this.featsByCanonical.set(cname, card);
      });

      // 7. Weapon Masteries
      (ruleset2024.weaponMasteries || []).forEach(wm => {
        this.weaponMasteriesById.set(wm.id, wm);
      });

      // 8. Conditions
      (ruleset2024.conditions || []).forEach(cond => {
        this.conditionsById.set(cond.id, cond);
      });
    }

    findSpell(idOrName) {
      if (!idOrName) return null;
      if (this.spellsById.has(idOrName)) return this.spellsById.get(idOrName);
      return this.spellsByCanonical.get(canonicalName(idOrName)) || null;
    }

    findItem(idOrName) {
      if (!idOrName) return null;
      if (this.itemsById.has(idOrName)) return this.itemsById.get(idOrName);
      return this.itemsByCanonical.get(canonicalName(idOrName)) || null;
    }

    findSpecies(idOrName) {
      if (!idOrName) return null;
      if (this.speciesById.has(idOrName)) return this.speciesById.get(idOrName);
      return this.speciesByCanonical.get(canonicalName(idOrName)) || null;
    }

    findClass(idOrName) {
      if (!idOrName) return null;
      if (this.classesById.has(idOrName)) return this.classesById.get(idOrName);
      return this.classesByCanonical.get(canonicalName(idOrName)) || null;
    }

    findSubclass(id) {
      return this.subclassesById.get(id) || null;
    }

    findBackground(idOrName) {
      if (!idOrName) return null;
      if (this.backgroundsById.has(idOrName)) return this.backgroundsById.get(idOrName);
      return this.backgroundsByCanonical.get(canonicalName(idOrName)) || null;
    }

    findFeat(idOrName) {
      if (!idOrName) return null;
      if (this.featsById.has(idOrName)) return this.featsById.get(idOrName);
      return this.featsByCanonical.get(canonicalName(idOrName)) || null;
    }

    findCondition(id) {
      return this.conditionsById.get(id) || null;
    }

    getSpeciesList() {
      return Array.from(this.speciesById.values());
    }

    getBackgroundsList() {
      return Array.from(this.backgroundsById.values());
    }

    getClassesList() {
      return Array.from(this.classesById.values());
    }

    getFeatsList(category = null) {
      const all = Array.from(this.featsById.values());
      return category ? all.filter(f => f.category === category) : all;
    }

    getWeaponMasteriesList() {
      return Array.from(this.weaponMasteriesById.values());
    }

    getConditionsList() {
      return Array.from(this.conditionsById.values());
    }
  }

  return {
    canonicalName,
    slugify,
    CatalogRegistry,
    instance: new CatalogRegistry()
  };
});
