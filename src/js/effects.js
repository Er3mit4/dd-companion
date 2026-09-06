// src/js/effects.js - Motor de efeitos estruturados, condições 2024 e concentração

(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.D1Effects = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const CONDITIONS_2024 = {
    'cond-amedrontado': { name: 'Amedrontado', disadvantageOnAttacks: true, disadvantageOnChecks: true },
    'cond-agarrado': { name: 'Agarrado', speedZero: true, disadvantageOnAttacksAgainstOthers: true },
    'cond-atordoado': { name: 'Atordoado', incapacitated: true, autoFailStrDex: true, attacksAgainstHaveAdvantage: true },
    'cond-caido': { name: 'Caído', disadvantageOnAttacks: true, meleeAttacksAgainstHaveAdvantage: true },
    'cond-cego': { name: 'Cego', disadvantageOnAttacks: true, attacksAgainstHaveAdvantage: true },
    'cond-enfeiticado': { name: 'Enfeitiçado', cannotAttackCharmer: true },
    'cond-envenenado': { name: 'Envenenado', disadvantageOnAttacks: true, disadvantageOnChecks: true },
    'cond-exaustao': { name: 'Exaustão', hasLevels: true },
    'cond-incapacitado': { name: 'Incapacitado', incapacitated: true, breaksConcentration: true },
    'cond-inconsciente': { name: 'Inconsciente', incapacitated: true, autoFailStrDex: true, attacksAgainstHaveAdvantage: true },
    'cond-invisivel': { name: 'Invisível', advantageOnAttacks: true, attacksAgainstHaveDisadvantage: true },
    'cond-paralisado': { name: 'Paralisado', incapacitated: true, autoFailStrDex: true, attacksAgainstHaveAdvantage: true },
    'cond-petrificado': { name: 'Petrificado', incapacitated: true, resistanceAllDamage: true },
    'cond-preso': { name: 'Preso / Impedido', speedZero: true, disadvantageOnAttacks: true, attacksAgainstHaveAdvantage: true }
  };

  function getConditions(character) {
    return character.session?.conditions || [];
  }

  function hasCondition(character, conditionId) {
    return getConditions(character).some(c => c.conditionId === conditionId);
  }

  function getExhaustionLevel(character) {
    const cond = getConditions(character).find(c => c.conditionId === 'cond-exaustao');
    return cond ? Math.max(0, Math.min(6, Number(cond.level) || 1)) : 0;
  }

  function applyCondition(character, conditionId, level = 1) {
    if (!character.session) character.session = {};
    if (!character.session.conditions) character.session.conditions = [];

    const existingIndex = character.session.conditions.findIndex(c => c.conditionId === conditionId);
    if (existingIndex >= 0) {
      if (conditionId === 'cond-exaustao') {
        const nextLv = Math.min(6, (character.session.conditions[existingIndex].level || 1) + 1);
        character.session.conditions[existingIndex].level = nextLv;
      }
      return character.session.conditions;
    }

    const newCond = {
      conditionId,
      level: conditionId === 'cond-exaustao' ? Math.max(1, Math.min(6, level)) : 1,
      appliedAt: new Date().toISOString()
    };

    character.session.conditions.push(newCond);

    // Se ficar Incapacitado, Inconsciente, Paralisado ou Atordoado, quebra concentração automaticamente
    const meta = CONDITIONS_2024[conditionId];
    if (meta?.incapacitated || meta?.breaksConcentration) {
      dropConcentration(character);
    }

    return character.session.conditions;
  }

  function removeCondition(character, conditionId) {
    if (!character.session?.conditions) return [];
    if (conditionId === 'cond-exaustao') {
      const existing = character.session.conditions.find(c => c.conditionId === 'cond-exaustao');
      if (existing && existing.level > 1) {
        existing.level -= 1;
        return character.session.conditions;
      }
    }
    character.session.conditions = character.session.conditions.filter(c => c.conditionId !== conditionId);
    return character.session.conditions;
  }

  function setConcentration(character, spellId, spellName) {
    if (!character.session) character.session = {};
    const previous = character.session.concentration;
    character.session.concentration = {
      spellId,
      spellName: spellName || spellId,
      startedAt: new Date().toISOString()
    };
    return {
      replaced: Boolean(previous && previous.spellId !== spellId),
      previous
    };
  }

  function dropConcentration(character) {
    if (!character.session) character.session = {};
    const previous = character.session.concentration;
    character.session.concentration = null;
    return previous;
  }

  function checkConcentrationDC(damageTaken) {
    const dmg = Math.max(0, Number(damageTaken) || 0);
    return Math.max(10, Math.floor(dmg / 2));
  }

  return {
    CONDITIONS_2024,
    getConditions,
    hasCondition,
    getExhaustionLevel,
    applyCondition,
    removeCondition,
    setConcentration,
    dropConcentration,
    checkConcentrationDC
  };
});
