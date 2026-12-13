import os
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '../..', 'src'))

from planit import *
from planit.converter import DemandsConverter
from test_utils import PlanitTestCase

ABSOLUTE_PATH = os.path.dirname(__file__)
ABSOLUTE_PATH_TEST_DATA = os.path.join(ABSOLUTE_PATH, '..', '..', 'testdata')
ABSOLUTE_PATH_TEST_DATA_CONVERTER = os.path.join(ABSOLUTE_PATH_TEST_DATA, 'converter')

TNTP_PATH = os.path.join(ABSOLUTE_PATH_TEST_DATA_CONVERTER, 'tntp')
TNTP_INPUT_PATH = os.path.join(TNTP_PATH, 'input')
TNTP_OUTPUT_PATH = os.path.join(TNTP_PATH, 'output', 'planit')
TNTP_SETTINGS_PATH = os.path.join(ABSOLUTE_PATH, '..', 'conversion_properties', 'settings')
PLANIT_WRITER_SETTINGS_FILE_PATH = os.path.join(TNTP_INPUT_PATH, "planit_writer_tntp.yaml")


class TestSuiteConverterTntp(PlanitTestCase):
    """ We are testing here if planit_conversions are runnable. We do not actually test the validity of the results
        as this is being done on the Java side. Here, we just make sure the readers and writers are made from settings
        files and the run does not yield any errors/exceptions
    """

    def test_network_converter_tntp2planit(self) -> None:
        # the Sioux Falls network converted with the TNTP network reader made from a settings file, the network file
        # columns left to their default
        start_time = time.time()
        network_converter: NetworkConverter = self.converter(ConverterType.NETWORK)
        tntp_reader = network_converter.create_reader(
            NetworkReaderType.TNTP, os.path.join(TNTP_INPUT_PATH, "tntp_network_reader_sioux_falls.yaml"))
        planit_writer = network_converter.create_writer(NetworkWriterType.PLANIT, PLANIT_WRITER_SETTINGS_FILE_PATH)

        network_converter.convert(tntp_reader, planit_writer)
        assert os.path.getmtime(os.path.join(TNTP_OUTPUT_PATH, "network.xml")) >= start_time

    def test_network_zoning_demands_converter_tntp2planit(self) -> None:
        # the Chicago Sketch network, zoning and demands converted with the three TNTP readers made from settings
        # files, the network file columns left to their default
        start_time = time.time()
        network_reader = self.converter(ConverterType.NETWORK).create_reader(
            NetworkReaderType.TNTP, os.path.join(TNTP_SETTINGS_PATH, "tntp_network_reader.yaml"))
        zoning_reader = self.converter(ConverterType.ZONING).create_reader(
            ZoningReaderType.TNTP, os.path.join(TNTP_SETTINGS_PATH, "tntp_zoning_reader.yaml"), network_reader)
        demand_converter: DemandsConverter = self.converter(ConverterType.DEMANDS)
        demands_reader = demand_converter.create_reader(
            DemandsReaderType.TNTP, os.path.join(TNTP_SETTINGS_PATH, "tntp_demands_reader.yaml"), zoning_reader)
        planit_writer = demand_converter.create_writer(DemandsWriterType.PLANIT, PLANIT_WRITER_SETTINGS_FILE_PATH)

        demand_converter.convert(demands_reader, planit_writer)
        assert os.path.getmtime(os.path.join(TNTP_OUTPUT_PATH, "demands.xml")) >= start_time


if __name__ == '__main__':
    unittest.main()
