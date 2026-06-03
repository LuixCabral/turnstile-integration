import unittest
from datetime import datetime

from Components.Extractor import Extractor


class FakeResult:
    def __init__(self, rows):
        self.rows = rows

    def mappings(self):
        return self

    def first(self):
        return self.rows[0] if self.rows else None

    def __iter__(self):
        return iter(self.rows)


class FakeConnection:
    def __init__(self, results):
        self.results = list(results)
        self.calls = []

    def execute(self, query, params=None):
        self.calls.append((str(query), params))
        return FakeResult(self.results.pop(0))


class ExtractorTests(unittest.TestCase):
    def test_first_fetch_initializes_watermark_without_logs(self):
        start = datetime(2026, 5, 18, 9, 0, 0)
        connection = FakeConnection(
            [
                [{"current_dt": start}],
                [{"max_codigo": 42}],
            ]
        )
        extractor = Extractor(connection)

        logs, checkpoint = extractor.fetch_logs(limit=20)

        self.assertEqual([], logs)
        self.assertIsNone(checkpoint)
        self.assertEqual(start, extractor.last_datahora)
        self.assertEqual(42, extractor.last_codigo)
        self.assertIn("FROM dbo.NotificacaoMonitoramento", connection.calls[1][0])

    def test_fetch_returns_checkpoint_for_last_row_without_committing(self):
        start = datetime(2026, 5, 18, 9, 0, 0)
        end = datetime(2026, 5, 18, 9, 1, 0)
        row_time = datetime(2026, 5, 18, 9, 0, 30)
        connection = FakeConnection(
            [
                [{"current_dt": end}],
                [
                    {
                        "Documento": "12345678900",
                        "Perfil": 1,
                        "Codigo": 501,
                        "Cartao": "ABC",
                        "DataHora": row_time,
                        "_CheckpointCodigo": 43,
                    },
                    {
                        "Documento": "98765432100",
                        "Perfil": 2,
                        "Codigo": 502,
                        "Cartao": "DEF",
                        "DataHora": row_time,
                        "_CheckpointCodigo": 44,
                    },
                ],
            ]
        )
        extractor = Extractor(connection)
        extractor.last_datahora = start
        extractor.last_codigo = 42

        logs, checkpoint = extractor.fetch_logs(limit=2)

        self.assertEqual(
            [
                {
                    "Documento": "12345678900",
                    "Perfil": 1,
                    "Codigo": 501,
                    "Cartao": "ABC",
                    "DataHora": row_time.isoformat(),
                },
                {
                    "Documento": "98765432100",
                    "Perfil": 2,
                    "Codigo": 502,
                    "Cartao": "DEF",
                    "DataHora": row_time.isoformat(),
                },
            ],
            logs,
        )
        self.assertEqual({"DataHora": row_time, "Codigo": 44}, checkpoint)
        self.assertEqual(start, extractor.last_datahora)
        self.assertEqual(42, extractor.last_codigo)

    def test_commit_watermark_advances_after_success(self):
        row_time = datetime(2026, 5, 18, 9, 0, 30)
        extractor = Extractor(FakeConnection([]))

        extractor.commit_watermark({"DataHora": row_time, "Codigo": 44})

        self.assertEqual(row_time, extractor.last_datahora)
        self.assertEqual(44, extractor.last_codigo)

    def test_query_uses_codigo_tie_breaker(self):
        start = datetime(2026, 5, 18, 9, 0, 0)
        end = datetime(2026, 5, 18, 9, 1, 0)
        connection = FakeConnection(
            [
                [{"current_dt": end}],
                [],
            ]
        )
        extractor = Extractor(connection)
        extractor.last_datahora = start
        extractor.last_codigo = 42

        logs, checkpoint = extractor.fetch_logs(limit=2)

        query, params = connection.calls[1]
        self.assertEqual([], logs)
        self.assertIsNone(checkpoint)
        self.assertIn("FROM dbo.NotificacaoMonitoramento AS n", query)
        self.assertIn("INNER JOIN dbo.Funcionarios AS f", query)
        self.assertNotIn("f.Matricula AS RA", query)
        self.assertNotIn("f.Matricula", query)
        self.assertIn("f.Documento", query)
        self.assertIn("f.COD_PERFIL AS Perfil", query)
        self.assertIn(
            "NULLIF(NULLIF(LTRIM(RTRIM(f.Documento)), ''), 'NULL') IS NOT NULL",
            query,
        )
        self.assertIn("n.COD_PESSOA AS Codigo", query)
        self.assertIn("n.Codigo AS _CheckpointCodigo", query)
        self.assertIn("ON f.COD_PESSOA = n.COD_PESSOA", query)
        self.assertIn("n.Codigo > :last_codigo", query)
        self.assertIn("ORDER BY n.DataHora ASC, n.Codigo ASC", query)
        self.assertEqual(
            {"last_datahora": start, "last_codigo": 42, "end_ts": end},
            params,
        )


if __name__ == "__main__":
    unittest.main()
