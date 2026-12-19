import unittest

from endpoints.alignments import InfixType
from fastapi import HTTPException

from backend.api.routes.rca.rca import (
    RcaAnalysisRequest,
    RcaMethod,
    RcaVariant,
    analyse,
)


class RcaRouteTest(unittest.TestCase):
    def test_unimplemented_methods_return_explicit_not_implemented_errors(self):
        variant = RcaVariant(
            variant={},
            count=1,
            infixType=InfixType.NOT_AN_INFIX,
        )

        for method in RcaMethod:
            with self.subTest(method=method):
                request = RcaAnalysisRequest(
                    method=method,
                    variants=[variant],
                )

                with self.assertRaises(HTTPException) as error:
                    analyse(request)

                self.assertEqual(error.exception.status_code, 501)
                self.assertIn(method.value, error.exception.detail)


if __name__ == "__main__":
    unittest.main()
