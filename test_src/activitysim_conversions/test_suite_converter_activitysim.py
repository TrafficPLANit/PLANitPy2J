import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '../..', 'src'))

from planit import *
from test_utils import PlanitTestCase

ABSOLUTE_PATH = os.path.dirname(__file__)
ABSOLUTE_PATH_TEST_DATA = os.path.join(ABSOLUTE_PATH, '..', '..', 'testdata')
ABSOLUTE_PATH_TEST_DATA_CONVERTER = os.path.join(ABSOLUTE_PATH_TEST_DATA, 'converter')

ACTIVITYSIM_PATH = os.path.join(ABSOLUTE_PATH_TEST_DATA_CONVERTER, 'activitysim')
ACTIVITYSIM_INPUT_PATH = os.path.join(ACTIVITYSIM_PATH, 'input')
ACTIVITYSIM_OUTPUT_PATH = os.path.join(ACTIVITYSIM_PATH, 'output', 'planit')

# the trips of the minimal Sydney sample, 100 households of ActivitySim's Sydney sample, all of which PLANit keeps
SYDNEY_SAMPLE_TRIPS = 872


class TestSuiteConverterActivitySim(PlanitTestCase):
    """ We are testing here if ActivitySim conversions are runnable. We do not actually test the validity of the
        results as this is being done on the Java side. Here, we just make sure the readers and writers are made from
        settings files and the run does not yield any errors/exceptions
    """

    def test_discrete_demands_converter_activitysim2planit(self) -> None:
        # ActivitySim's Sydney sample converted to PLANit discrete demands, the reader made from settings files naming
        # the PLANit travel zones, the writer given no zoning: the converter hands it the zoning the reader read
        discrete_demands_converter = self.converter(ConverterType.DISCRETE_DEMANDS)
        activitysim_reader = discrete_demands_converter.create_reader(
            DiscreteDemandsReaderType.ACTIVITYSIM,
            os.path.join(ACTIVITYSIM_INPUT_PATH, "activitysim_reader_sydney_sample.yaml"))
        planit_writer = discrete_demands_converter.create_writer(
            DiscreteDemandsWriterType.PLANIT, os.path.join(ACTIVITYSIM_INPUT_PATH, "planit_writer_sydney_sample.yaml"))
        discrete_demands_converter.convert(activitysim_reader, planit_writer)

        written_demands = Path(ACTIVITYSIM_OUTPUT_PATH, "discrete_demands.xml").read_text()
        assert written_demands.count("<trip ") == SYDNEY_SAMPLE_TRIPS


if __name__ == '__main__':
    unittest.main()
