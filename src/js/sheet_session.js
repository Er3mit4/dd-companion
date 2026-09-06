// src/js/sheet_session.js - Lógica de combate, sessão, dano, cura, descansos e rolagens

(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.D1SheetSession = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  function applyDamage(character, derivedStats, amount) {
    const dmg = Math.max(0, Number(amount) || 0);
    if (!character.session) character.session = {};
    if (!character.session.hp) character.session.hp = {};

    let currentHp = character.session.hp.current !== undefined ? character.session.hp.current : (derivedStats?.hpMax || 10);
    let tempHp = Number(character.session.hp.temp) || 0;

    let remainingDmg = dmg;
    if (tempHp > 0) {
      if (tempHp >= remainingDmg) {
        tempHp -= remainingDmg;
        remainingDmg = 0;
      } else {
        remainingDmg -= tempHp;
        tempHp = 0;
      }
    }

    const wasAboveZero = currentHp > 0;
    currentHp = Math.max(0, currentHp - remainingDmg);

    character.session.hp.current = currentHp;
    character.session.hp.temp = tempHp;

    const results = {
      damageDealt: dmg,
      currentHp,
      tempHp,
      fellUnconscious: wasAboveZero && currentHp === 0,
      concentrationCheckRequired: Boolean(character.session.concentration && dmg > 0),
      concentrationDC: Math.max(10, Math.floor(dmg / 2))
    };

    if (currentHp === 0 && !wasAboveZero) {
      // Já estava a 0 PV e sofreu dano: marca falha em teste de morte
      if (!character.session.deathSaves) character.session.deathSaves = { successes: 0, failures: 0 };
      character.session.deathSaves.failures = Math.min(3, (character.session.deathSaves.failures || 0) + 1);
      results.deathSaveFailureAdded = true;
    }

    return results;
  }

  function applyHealing(character, derivedStats, amount) {
    const heal = Math.max(0, Number(amount) || 0);
    if (!character.session) character.session = {};
    if (!character.session.hp) character.session.hp = {};

    const maxHp = derivedStats?.hpMax || 10;
    let currentHp = character.session.hp.current !== undefined ? character.session.hp.current : maxHp;
    const wasZero = currentHp === 0;

    currentHp = Math.min(maxHp, currentHp + heal);
    character.session.hp.current = currentHp;

    if (wasZero && currentHp > 0) {
      // Acorda e zera testes de morte
      if (character.session.deathSaves) {
        character.session.deathSaves = { successes: 0, failures: 0 };
      }
      if (character.session.conditions) {
        character.session.conditions = character.session.conditions.filter(c => c.conditionId !== 'cond-inconsciente');
      }
    }

    return {
      healingApplied: heal,
      currentHp,
      wokeUp: wasZero && currentHp > 0
    };
  }

  function applyTempHp(character, amount) {
    const temp = Math.max(0, Number(amount) || 0);
    if (!character.session) character.session = {};
    if (!character.session.hp) character.session.hp = {};

    const existing = Number(character.session.hp.temp) || 0;
    character.session.hp.temp = Math.max(existing, temp);
    return character.session.hp.temp;
  }

  function rollDeathSave(character, physicalRoll = null) {
    if (!character.session) character.session = {};
    if (!character.session.deathSaves) character.session.deathSaves = { successes: 0, failures: 0 };

    const roll = physicalRoll !== null ? Number(physicalRoll) : Math.floor(Math.random() * 20) + 1;
    let outcome = '';

    if (roll === 20) {
      // 20 natural cura 1 PV e recupera consciência imediatamente
      character.session.hp.current = 1;
      character.session.deathSaves = { successes: 0, failures: 0 };
      outcome = 'critical_success';
    } else if (roll === 1) {
      // 1 natural são 2 falhas
      character.session.deathSaves.failures = Math.min(3, (character.session.deathSaves.failures || 0) + 2);
      outcome = 'critical_failure';
    } else if (roll >= 10) {
      character.session.deathSaves.successes = Math.min(3, (character.session.deathSaves.successes || 0) + 1);
      outcome = 'success';
    } else {
      character.session.deathSaves.failures = Math.min(3, (character.session.deathSaves.failures || 0) + 1);
      outcome = 'failure';
    }

    return {
      roll,
      outcome,
      successes: character.session.deathSaves.successes,
      failures: character.session.deathSaves.failures,
      isDead: character.session.deathSaves.failures >= 3,
      isStable: character.session.deathSaves.successes >= 3
    };
  }

  function shortRest(character, derivedStats, hitDiceToSpend = 1, customRolls = null) {
    if (!character.session) character.session = {};
    if (!character.session.hitDice) character.session.hitDice = { spent: 0, total: derivedStats?.level || 1 };

    const totalDice = derivedStats?.level || 1;
    const currentSpent = character.session.hitDice.spent || 0;
    const available = Math.max(0, totalDice - currentSpent);
    const toSpend = Math.min(available, Math.max(0, Number(hitDiceToSpend) || 1));

    let healed = 0;
    const conMod = derivedStats?.modifiers?.con || 0;

    for (let i = 0; i < toSpend; i++) {
      let dieRoll;
      if (customRolls && customRolls[i] !== undefined) {
        dieRoll = Number(customRolls[i]);
      } else {
        const dieSize = 10; // default d10
        dieRoll = Math.floor(Math.random() * dieSize) + 1;
      }
      healed += Math.max(1, dieRoll + conMod);
    }

    character.session.hitDice.spent = currentSpent + toSpend;
    applyHealing(character, derivedStats, healed);

    // Recupera magias de Bruxo (Magia de Pacto)
    const classId = character.build?.classId;
    if (classId === 'classe-bruxo') {
      character.session.spellSlotsExpended = {};
    }

    return {
      hitDiceSpent: toSpend,
      hpRestored: healed,
      remainingHitDice: totalDice - character.session.hitDice.spent
    };
  }

  function longRest(character, derivedStats) {
    if (!character.session) character.session = {};

    // 1. Restaura PV ao máximo
    const maxHp = derivedStats?.hpMax || 10;
    character.session.hp = {
      current: maxHp,
      temp: 0
    };

    // 2. Recupera metade dos Dados de Vida totais (mínimo 1)
    const totalDice = derivedStats?.level || 1;
    const diceRecovered = Math.max(1, Math.floor(totalDice / 2));
    const currentSpent = character.session.hitDice?.spent || 0;
    character.session.hitDice = {
      total: totalDice,
      spent: Math.max(0, currentSpent - diceRecovered)
    };

    // 3. Limpa testes de morte
    character.session.deathSaves = { successes: 0, failures: 0 };

    // 4. Restaura todos os espaços de magia
    character.session.spellSlotsExpended = {};

    // 5. Reduz 1 nível de exaustão
    if (character.session.conditions) {
      const exCond = character.session.conditions.find(c => c.conditionId === 'cond-exaustao');
      if (exCond) {
        exCond.level = (exCond.level || 1) - 1;
        if (exCond.level <= 0) {
          character.session.conditions = character.session.conditions.filter(c => c.conditionId !== 'cond-exaustao');
        }
      }
    }

    return {
      currentHp: maxHp,
      diceRecovered,
      remainingSpentDice: character.session.hitDice.spent
    };
  }

  function rollDice(formula, modifier = 0, physicalRoll = null) {
    if (physicalRoll !== null && physicalRoll !== undefined) {
      const natural = Number(physicalRoll);
      return {
        formula: 'Dado físico',
        natural,
        modifier,
        total: natural + modifier,
        isCritical: natural === 20,
        isFumble: natural === 1
      };
    }

    const natural = Math.floor(Math.random() * 20) + 1;
    return {
      formula: formula || '1d20',
      natural,
      modifier,
      total: natural + modifier,
      isCritical: natural === 20,
      isFumble: natural === 1
    };
  }

  return {
    applyDamage,
    applyHealing,
    applyTempHp,
    rollDeathSave,
    shortRest,
    longRest,
    rollDice
  };
});
