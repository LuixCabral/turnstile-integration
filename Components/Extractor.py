import json
from datetime import datetime

from sqlalchemy import text


class Extractor:
    def __init__(self, connection):
        self.connection = connection
        self.last_datahora = None
        self.last_codigo = None

    def fetch_logs(self, limit=20):
        safe_limit = self._safe_limit(limit)

        try:
            current_dt = self._get_current_timestamp()

            if self.last_datahora is None:
                self._initialize_watermark(current_dt)
                return [], None

            rows = self._fetch_rows(safe_limit, current_dt)
            if not rows:
                return [], None

            print(f"Successfully fetched {len(rows)} logs from the database.")

            logs = self._format_logs(rows)
            print("Logs payload format:")
            print(json.dumps({"logs": logs}, indent=2))

            return logs, self._checkpoint_from_rows(rows)
        except Exception as e:
            print(f"Error fetching logs: {e}")
            return [], None

    def _safe_limit(self, limit):
        try:
            return max(1, int(limit))
        except (TypeError, ValueError):
            return 20

    def _get_current_timestamp(self):
        return self.connection.execute(
            text("SELECT CURRENT_TIMESTAMP AS current_dt")
        ).mappings().first()["current_dt"]

    def _initialize_watermark(self, current_dt):
        max_codigo = self.connection.execute(
            text(
                "SELECT MAX(Codigo) AS max_codigo "
                "FROM dbo.NotificacaoMonitoramento "
                "WHERE DataHora <= :datahora"
            ),
            {"datahora": current_dt},
        ).mappings().first()

        self.last_datahora = current_dt
        self.last_codigo = max_codigo["max_codigo"] or 0

    def _fetch_rows(self, limit, current_dt):
        query = self._build_fetch_query(limit)
        params = {
            "last_datahora": self.last_datahora,
            "last_codigo": self.last_codigo,
            "end_ts": current_dt,
        }

        return list(self.connection.execute(query, params).mappings())

    def _build_fetch_query(self, limit):
        return text(
            f"SELECT TOP ({limit}) "
            "f.Documento, "
            "f.COD_PERFIL AS Perfil, "
            "n.COD_PESSOA AS Codigo, "
            "n.Cartao, "
            "n.DataHora, "
            "n.LocalOrigem, "
            "n.LocalDestino, "
            "n.Codigo AS _CheckpointCodigo "
            "FROM dbo.NotificacaoMonitoramento AS n "
            "INNER JOIN dbo.Funcionarios AS f "
            "ON f.COD_PESSOA = n.COD_PESSOA "
            "WHERE n.DataHora <= :end_ts "
            "AND f.Documento IS NOT NULL "
            "AND f.Documento <> '' "
            "AND f.Documento <> 'NULL' "
            "AND NOT (n.LocalOrigem = 0 AND n.LocalDestino = 0)"
            "AND (n.DataHora > :last_datahora "
            "OR (n.DataHora = :last_datahora AND n.Codigo > :last_codigo)) "
            "ORDER BY n.DataHora ASC, n.Codigo ASC"
        )

    def _format_logs(self, rows):
        return [
            {
                key: value.isoformat() if isinstance(value, datetime) else value
                for key, value in row.items()
                if key != "_CheckpointCodigo"
            }
            for row in rows
        ]

    def _checkpoint_from_rows(self, rows):
        last_row = rows[-1]

        return {
            "DataHora": last_row["DataHora"],
            "Codigo": last_row["_CheckpointCodigo"],
        }

    def commit_watermark(self, checkpoint):
        if not checkpoint:
            return

        self.last_datahora = checkpoint["DataHora"]
        self.last_codigo = checkpoint["Codigo"]
