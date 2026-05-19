# Serveur MCP MediGraph

Ce serveur expose deux tools MCP simples pour la démonstration académique:

- `academic_safety_notice`
- `clinical_red_flags`

Exécution:

```bash
python mcp_server/server.py
```

Le backend possède aussi un adaptateur local dans `backend/app/tools/mcp_client.py` afin de rester utilisable même si le serveur MCP n'est pas lancé pendant une soutenance.
