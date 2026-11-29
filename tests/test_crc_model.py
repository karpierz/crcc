# Copyright (c) 1994 Adam Karpierz
# SPDX-License-Identifier: Zlib

import unittest
from unittest import mock
import sys
import itertools

import crcc as crc
from utlx.platform import is_windows


class CrcTestCase(unittest.TestCase):

    def setUp(self):

        self.check_seq = b"123456789"

        self.crc_models = (crc.model_t * (4 + 1))(
            # name                width  poly        init        refin  refout xorout      check #
            #------------------------------------------------------------------------------------#
            crc.model(b"XXX-32", 32, 0x04C11DB7, 0xFFFFFFFF, True,  True,  0xFFFFFFFF, 0xCBF43926),
            crc.model(b"YYY-32", 32, 0x04C11DB7, 0xFFFFFFFF, False, False, 0xFFFFFFFF, 0xFC891918),
            crc.model(b"ZZZ-32", 32, 0x04C11DB7, 0xFFFFFFFF, False, True,  0xFFFFFFFF, 0x1898913F),
            crc.model(b"RRR-32", 32, 0x04C11DB7, 0xFFFFFFFF, True,  False, 0xFFFFFFFF, 0x649C2FD3),
        )

        # Hacks to initialize predefined models table (only needed
        # when we iterate over the table by the index).
        crc.predefined_model_by_name(b"")

        self.crc_predefined_model_names = [crc_model.name.decode()
                                           for crc_model in crc.predefined_models]
        self.crc_model_names = []
        for crc_model in self.crc_models:  # pragma: no cover
            if crc_model.width == 0: break
            self.crc_model_names.append(crc_model.name.decode())

    def test_dll_nonexistent(self):
        from pathlib import Path
        real_exists=Path.exists

        def fake_exists(path):
            return False if path.name == "crc.pyd" else real_exists(path)

        self._clear_platform_modules()
        try:
            # with mock.patch("sysconfig.get_config_var",
            #                 return_value=".nonexistent"), \
            with mock.patch.object(Path, "exists", autospec=True,
                                   side_effect=fake_exists), \
                 self.assertRaises(ImportError) as exc:
                import crcc._platform
        finally:
            self._clear_platform_modules()
        import crcc._platform
        self.assertIn("Shared library not found: ", str(exc.exception))

    def _clear_platform_modules(self):
        for name in ("crcc._platform.windows",
                     "crcc._platform.linux",
                     "crcc._platform.macos",
                     "crcc._platform"):
            sys.modules.pop(name, None)

    def test_predefined_models(self):
        """Test of predefined CRC models"""
        print()
        for crc_model in crc.predefined_models:
            crc_result = crc.init(crc_model)
            crc_result = crc.update(crc_model, self.check_seq, 9, crc_result)
            crc_result = crc.final(crc_model, crc_result)
            self.assertEqual(crc_result, crc_model.check)
            print("{:>22}: {:016X}".format(crc_model.name.decode(), crc_result))

    def test_user_models(self):
        """Test of user-defined CRC models"""
        print()
        for crc_model in self.crc_models:  # pragma: no cover
            if crc_model.width == 0: break
            crc_result = crc.init(crc_model)
            crc_result = crc.update(crc_model, self.check_seq, 9, crc_result)
            crc_result = crc.final(crc_model, crc_result)
            self.assertEqual(crc_result, crc_model.check)
            print("{:>22}: {:016X}".format(crc_model.name.decode(), crc_result))

    def test_predefined_models_by_name(self):
        """Test of predefined CRC models by model name"""
        print()
        for name in self.crc_predefined_model_names:
            crc_model = crc.predefined_model_by_name(name.encode())[0]
            self.assertEqual(name, crc_model.name.decode())
            crc_result = crc.init(crc_model)
            crc_result = crc.update(crc_model, self.check_seq, 9, crc_result)
            crc_result = crc.final(crc_model, crc_result)
            self.assertEqual(crc_result, crc_model.check)
            print("{:>22}: {:016X}".format(crc_model.name.decode(), crc_result))

    def test_user_models_by_name(self):
        """Test of user-defined CRC models by model name"""
        print()
        for name in self.crc_model_names:
            crc_model = crc.model_by_name(name.encode(), self.crc_models)[0]
            self.assertEqual(name, crc_model.name.decode())
            crc_result = crc.init(crc_model)
            crc_result = crc.update(crc_model, self.check_seq, 9, crc_result)
            crc_result = crc.final(crc_model, crc_result)
            self.assertEqual(crc_result, crc_model.check)
            print("{:>22}: {:016X}".format(crc_model.name.decode(), crc_result))
