import { customEndpointKeyIds } from './custom-endpoint.js';
import { endpointScopeOfKey } from '../lib/endpoint-scope.js';
/**
 * Upsert one media model row against an ALREADY-resolved endpoint key, inside
 * the caller's transaction. A model already on this endpoint keeps its key;
 * the same model on another endpoint gets a separate row.
 */
export function registerCustomMediaModel(db, keyId, entry) {
    const endpointKeyIds = customEndpointKeyIds(db, keyId);
    const endpointScope = endpointScopeOfKey(db, keyId);
    const modelId = entry.modelId;
    const quotaLabel = entry.quotaLabel?.trim() || 'custom endpoint';
    const isDecision = entry.modality === 'decision';
    const decisionFormat = isDecision ? entry.decisionFormat ?? null : null;
    const existingModel = db.prepare(`
    SELECT id, modality, priority, key_id
      FROM media_models
     WHERE platform = 'custom' AND model_id = ? AND endpoint_scope = ?
     LIMIT 1
  `).get(modelId, endpointScope);
    const bindKeyId = existingModel?.key_id != null && endpointKeyIds.has(existingModel.key_id)
        ? existingModel.key_id
        : keyId;
    const priority = existingModel && existingModel.modality === entry.modality
        ? existingModel.priority
        : db.prepare('SELECT COALESCE(MAX(priority), 0) AS maxPriority FROM media_models WHERE modality = ?')
            .get(entry.modality).maxPriority + 1;
    if (existingModel) {
        db.prepare(`
      UPDATE media_models
         SET display_name = COALESCE(?, display_name),
             modality = ?,
             priority = ?,
             enabled = 1,
             quota_label = ?,
             key_id = ?,
             source = 'user',
             decision_format = CASE WHEN ? = 1 THEN COALESCE(?, decision_format) ELSE NULL END
       WHERE id = ?
    `).run(entry.displayName, entry.modality, priority, quotaLabel, bindKeyId, isDecision ? 1 : 0, decisionFormat, existingModel.id);
        return { modelDbId: existingModel.id, model: modelId, modality: entry.modality, created: false };
    }
    const model = db.prepare(`
    INSERT INTO media_models
      (platform, model_id, display_name, modality, priority, enabled, quota_label, key_id, endpoint_scope, source, decision_format)
    VALUES ('custom', ?, ?, ?, ?, 1, ?, ?, ?, 'user', ?)
  `).run(modelId, entry.displayName ?? modelId, entry.modality, priority, quotaLabel, bindKeyId, endpointScope, decisionFormat);
    return { modelDbId: Number(model.lastInsertRowid), model: modelId, modality: entry.modality, created: true };
}
//# sourceMappingURL=custom-media-register.js.map