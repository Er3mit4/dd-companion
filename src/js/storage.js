// src/js/storage.js - Camada de armazenamento resiliente (CharacterV2) com backup e proteção contra corrupção

(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.D1Storage = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const KEY_V2 = 'd1.characterSheets.v2';
  const KEY_V1 = 'd1.characterSheets.v1';
  const KEY_BACKUP = 'd1.characterSheets.v1.backup';

  class ResilientCharacterStore {
    constructor(key = KEY_V2) {
      this.key = key;
      this.cache = null;
      this.lastRaw = null;
      this.hasCorruptedData = false;
      this.corruptedRaw = null;
      this.initListener();
    }

    initListener() {
      if (typeof window !== 'undefined' && window.addEventListener) {
        window.addEventListener('storage', event => {
          if (event.key === this.key) {
            this.cache = null; // invalida cache para forçar releitura da outra aba
            if (this.onExternalChange) {
              this.onExternalChange(event);
            }
          }
        });
      }
    }

    readRaw() {
      try {
        if (typeof localStorage === 'undefined') return '[]';
        return localStorage.getItem(this.key);
      } catch (err) {
        console.error('Falha de leitura do localStorage:', err);
        return null;
      }
    }

    readAll() {
      const raw = this.readRaw();
      if (raw === null || raw === undefined) {
        return this.cache || [];
      }
      if (raw === this.lastRaw && this.cache !== null) {
        return this.cache;
      }

      try {
        const parsed = JSON.parse(raw || '[]');
        if (!Array.isArray(parsed)) {
          throw new Error('Conteúdo do storage não é um array válido.');
        }
        this.cache = parsed;
        this.lastRaw = raw;
        this.hasCorruptedData = false;
        this.corruptedRaw = null;
        return parsed;
      } catch (err) {
        console.error('ERRO: Dados de fichas corrompidos no armazenamento local:', err);
        this.hasCorruptedData = true;
        this.corruptedRaw = raw;
        // Não sobrescrever! Retorna cache em memória existente ou dispara evento
        return this.cache || [];
      }
    }

    createBackup() {
      try {
        if (typeof localStorage === 'undefined') return;
        const currentV2 = localStorage.getItem(this.key);
        const legacyV1 = localStorage.getItem(KEY_V1);
        const backupPayload = {
          timestamp: new Date().toISOString(),
          v2: currentV2,
          v1: legacyV1
        };
        localStorage.setItem(KEY_BACKUP, JSON.stringify(backupPayload));
      } catch (err) {
        console.warn('Não foi possível gravar cópia de segurança prévia:', err);
      }
    }

    writeAll(sheets) {
      if (!Array.isArray(sheets)) {
        throw new Error('writeAll deve receber um array de fichas.');
      }
      if (this.hasCorruptedData) {
        throw new Error('Armazenamento bloqueado por segurança: há dados corrompidos não recuperados no storage.');
      }

      this.createBackup();

      try {
        const payload = JSON.stringify(sheets);
        localStorage.setItem(this.key, payload);
        this.cache = sheets;
        this.lastRaw = payload;
      } catch (err) {
        if (err.name === 'QuotaExceededError' || err.code === 22) {
          throw new Error('Espaço de armazenamento local esgotado (QuotaExceededError). Exporte e remova fichas antigas.');
        }
        throw err;
      }
    }

    async list() {
      return this.readAll().sort((a, b) => {
        const dateA = a.meta?.updatedAt || a.updatedAt || '';
        const dateB = b.meta?.updatedAt || b.updatedAt || '';
        return String(dateB).localeCompare(String(dateA));
      });
    }

    async get(id) {
      if (!id) return null;
      return this.readAll().find(s => s.id === id) || null;
    }

    async save(character) {
      if (!character || !character.id) {
        throw new Error('Ficha inválida: deve possuir um id.');
      }
      const now = new Date().toISOString();
      const currentRev = (character.meta?.revision || 0) + 1;

      const next = {
        ...character,
        meta: {
          ...(character.meta || {}),
          schemaVersion: 'v2',
          revision: currentRev,
          updatedAt: now,
          createdAt: character.meta?.createdAt || character.createdAt || now
        }
      };

      const sheets = [...this.readAll()];
      const index = sheets.findIndex(s => s.id === next.id);
      if (index >= 0) {
        sheets[index] = next;
      } else {
        sheets.push(next);
      }

      this.writeAll(sheets);
      return next;
    }

    async remove(id) {
      if (!id) return;
      const sheets = this.readAll().filter(s => s.id !== id);
      this.writeAll(sheets);
    }

    restoreFromBackup() {
      try {
        const raw = localStorage.getItem(KEY_BACKUP);
        if (!raw) throw new Error('Nenhuma cópia de segurança encontrada.');
        const backup = JSON.parse(raw);
        if (backup.v2) {
          localStorage.setItem(this.key, backup.v2);
          this.cache = null;
          this.hasCorruptedData = false;
          return this.readAll();
        }
        throw new Error('Cópia de segurança não contém dados V2.');
      } catch (err) {
        console.error('Falha ao restaurar cópia de segurança:', err);
        throw err;
      }
    }
  }

  return {
    KEY_V2,
    KEY_V1,
    KEY_BACKUP,
    ResilientCharacterStore,
    instance: new ResilientCharacterStore()
  };
});
