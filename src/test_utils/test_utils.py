import gc
import os
import unittest
from typing import List, Tuple

import pandas as pd
from planit import *
from builtins import staticmethod


class PlanItHelper:

    @staticmethod
    def run_test(
            planit: PlanitProject,
            max_iterations,
            epsilon,
            description,
            output_type_configuration_option,
            project_path=None,
            deactivate_file_output=False):
        """ Top-level method which runs unit tests.

        :param planit: PLANit object (with any required initial costs already defined
        :param max_iterations: the maximum number of iterations for the current unit test
        :param epsilon: the convergence epsilon for the current unit test
        :param description: the name to be used to identify input and output files
        :param output_type_configuration_option: used to specify which properties to remove from link output type
        configuration
        :param project_path: directory of XML input file (if omitted, defaults to None which will make methods use the
        current directory)
        :param deactivate_file_output: if True, deactivate the file output formatter and store results in memory only
        """
        planit.set(TrafficAssignment.TRADITIONAL_STATIC)
        # TODO : Add a unit test which testsX plan_it.assigment.physical_cost.set_default_parameters()
        # testRouteChoiceCompareWithOmniTRANS5() is a  good one for this
        planit.assignment.output_configuration.set_persist_only_final_Iteration(True)
        planit.assignment.activate_output(OutputType.LINK)
        planit.assignment.link_configuration.remove(OutputProperty.TIME_PERIOD_XML_ID)
        planit.assignment.link_configuration.remove(OutputProperty.TIME_PERIOD_ID)

        if output_type_configuration_option == 1:
            planit.assignment.link_configuration.remove(OutputProperty.MAXIMUM_SPEED)
        elif output_type_configuration_option == 2:
            planit.assignment.link_configuration.remove(OutputProperty.DOWNSTREAM_NODE_XML_ID)
            planit.assignment.link_configuration.remove(OutputProperty.UPSTREAM_NODE_XML_ID)

        planit.assignment.activate_output(OutputType.OD)
        planit.assignment.od_configuration.deactivate(SkimSubOutputType.NONE)
        planit.assignment.od_configuration.remove(OutputProperty.TIME_PERIOD_XML_ID)
        planit.assignment.od_configuration.remove(OutputProperty.RUN_ID)
        planit.assignment.activate_output(OutputType.PATH)
        planit.assignment.path_configuration.set_path_id_type(PathIdType.NODE_XML_ID)
        planit.assignment.gap_function.stop_criterion.set_max_iterations(max_iterations)
        planit.assignment.gap_function.stop_criterion.set_epsilon(epsilon)

        planit.activate(OutputFormatter.MEMORY)
        if deactivate_file_output:
            planit.deactivate(OutputFormatter.PLANIT_IO)
        else:
            planit.output.set_xml_name_root(description)
            planit.output.set_csv_name_root(description)
            if (project_path is not None):
                planit.output.set_output_directory(project_path)
        planit.run()
        return planit

    @staticmethod
    def run_test_with_zero_flow_outputs(plan_it: PlanitProject, max_iterations, epsilon, description,
                                        output_type_configuration_option, project_path=None,
                                        deactivate_file_output=False):
        """Top-level method which runs unit tests with zero flow outputs included.

        :param plan_it: PLANit object (with any required initial costs already defined
        :param max_iterations: the maximum number of iterations for the current unit test
        :param epsilon: the convergence epsilon for the current unit test
        :param description: the name to be used to identify input and output files
        :param output_type_configuration_option: used to specify which properties to remove from link output type
        configuration
        :param project_path: directory of XML input file (if omitted, defaults to None which will make methods use the
        current directory)
        :param deactivate_file_output: if True, deactivate the file output formatter and store results in memory only
        """
        plan_it.set(TrafficAssignment.TRADITIONAL_STATIC)
        # TODO : Add a unit test which testsX plan_it.assigment.physical_cost.set_default_parameters()
        # testRouteChoiceCompareWithOmniTRANS5() is a  good one for this
        plan_it.assignment.output_configuration.set_persist_only_final_Iteration(True)
        plan_it.assignment.output_configuration.set_persist_zero_flow(True)

        plan_it.assignment.activate_output(OutputType.LINK)
        plan_it.assignment.link_configuration.remove(OutputProperty.TIME_PERIOD_XML_ID)
        plan_it.assignment.link_configuration.remove(OutputProperty.TIME_PERIOD_ID)

        if output_type_configuration_option == 1:
            plan_it.assignment.link_configuration.remove(OutputProperty.MAXIMUM_SPEED)
        elif output_type_configuration_option == 2:
            plan_it.assignment.link_configuration.remove(OutputProperty.DOWNSTREAM_NODE_XML_ID)
            plan_it.assignment.link_configuration.remove(OutputProperty.UPSTREAM_NODE_XML_ID)

        plan_it.assignment.activate_output(OutputType.OD)
        plan_it.assignment.od_configuration.deactivate(SkimSubOutputType.NONE)
        plan_it.assignment.od_configuration.remove(OutputProperty.TIME_PERIOD_XML_ID)
        plan_it.assignment.od_configuration.remove(OutputProperty.RUN_ID)
        plan_it.assignment.activate_output(OutputType.PATH)
        plan_it.assignment.path_configuration.set_path_id_type(PathIdType.NODE_XML_ID)
        plan_it.assignment.gap_function.stop_criterion.set_max_iterations(max_iterations)
        plan_it.assignment.gap_function.stop_criterion.set_epsilon(epsilon)

        plan_it.activate(OutputFormatter.MEMORY)
        if deactivate_file_output:
            plan_it.deactivate(OutputFormatter.PLANIT_IO)
        else:
            plan_it.output.set_xml_name_root(description)
            plan_it.output.set_csv_name_root(description)
            if project_path is not None:
                plan_it.output.set_output_directory(project_path)
        plan_it.run()
        return plan_it

    @staticmethod
    def run_test_without_activating_outputs(plan_it: PlanitProject, max_iterations, epsilon, description,
                                            output_type_configuration_option, project_path=None,
                                            deactivate_file_output=False):
        """Top-level method which runs unit tests without activating output configurations (these should come on
        automatically)
        :param plan_it PLANit object (with any initial costs already defined)
        :param max_iterations the maximum number of iterations for the current unit test
        :param epsilon the convergence epsilon for the current unit test
        :param description the name to be used to identify input and output files
        :param output_type_configuration_option used to specify which properties to remove from link output type
        configuration
        :param project_path directory of XML input file (if omitted, defaults to None which will make methods use the
        current directory)
        :param deactivate_file_output if True, deactivate the file output formatter and store results in memory only
        """

        plan_it.set(TrafficAssignment.TRADITIONAL_STATIC)

        # TODO : Add a unit test which testsX plan_it.assigment.physical_cost.set_default_parameters()
        # testRouteChoiceCompareWithOmniTRANS5() is a  good one for this
        plan_it.assignment.output_configuration.set_persist_only_final_Iteration(True)
        plan_it.assignment.link_configuration.remove(OutputProperty.TIME_PERIOD_XML_ID)
        plan_it.assignment.link_configuration.remove(OutputProperty.TIME_PERIOD_ID)

        if output_type_configuration_option == 1:
            plan_it.assignment.link_configuration.remove(OutputProperty.MAXIMUM_SPEED)
        elif output_type_configuration_option == 2:
            plan_it.assignment.link_configuration.remove(OutputProperty.DOWNSTREAM_NODE_XML_ID)
            plan_it.assignment.link_configuration.remove(OutputProperty.UPSTREAM_NODE_XML_ID)

        # Note that OutputType.OD is deactivated, check later that no OD output file is created
        plan_it.assignment.activate_output(OutputType.OD)
        plan_it.assignment.deactivate_output(OutputType.OD)

        plan_it.assignment.path_configuration.set_path_id_type(PathIdType.NODE_XML_ID)
        plan_it.assignment.gap_function.stop_criterion.set_max_iterations(max_iterations)
        plan_it.assignment.gap_function.stop_criterion.set_epsilon(epsilon)

        plan_it.activate(OutputFormatter.MEMORY)
        if deactivate_file_output:
            plan_it.deactivate(OutputFormatter.PLANIT_IO)
        else:
            plan_it.output.set_xml_name_root(description)
            plan_it.output.set_csv_name_root(description)
            if project_path is not None:
                plan_it.output.set_output_directory(project_path)

        plan_it.run()
        plan_it.assignment.activate_output(OutputType.OD)
        return plan_it

    @staticmethod
    def delete_file(output_type: OutputType, description, file_name, project_path=None):
        """Delete an output file
        :param output_type type of the output file (link, origin-destination or path)
        :param description root name of the output file
        :param project_path directory of the output file
        """
        if project_path is None:
            project_path = os.getcwd()
        full_file_name = PlanItHelper.create_full_file_name(output_type, project_path, description, file_name)
        os.remove(full_file_name)

    @staticmethod
    def create_full_file_name(output_type: OutputType, project_path, description, file_name):
        """Create the long name of the output file (containing results created by the current test run)
        :param output_type type of the output file (link, origin-destination or path)
        :param description root name of the output file
        :param project_path directory of the output file
        :param file_name name of the file of standard results
        :return the name of the file containing the test results
        """
        type_name = None
        if output_type.value == "LINK":
            type_name = 'Link'
        elif output_type.value == "OD":
            type_name = 'Origin-Destination'
        else:
            type_name = "Path"

        full_file_name = project_path
        full_file_name += "\\"
        full_file_name += type_name
        full_file_name += "_"
        full_file_name += "RunId_0_"
        full_file_name += description
        full_file_name += "_"
        full_file_name += file_name
        return full_file_name

    @staticmethod
    def create_short_file_name(output_type: OutputType, project_path, file_name):
        """Create the short name of the output file (containing standard results)
        :param output_type type of the output file (link, origin-destination or path)
        :param project_path directory of the output file
        :param file_name name of the file of standard results
        :return the name of the file containing the standard results
        """
        if output_type.value == "LINK":
            type_name = 'Link'
        elif output_type.value == "OD":
            type_name = 'Origin-Destination'
        else:
            type_name = "Path"

        short_file_name = project_path
        short_file_name += "\\"
        short_file_name += type_name
        short_file_name += "_"
        short_file_name += file_name
        return short_file_name

    @staticmethod
    def compare_csv_files(csv_file_location1, csv_file_location2):
        """Compare the contents of two CSV files, returning true if they are equal, false otherwise
        :param csv_file_location1 first CSV file to be compared
        :param csv_file_location2 second CSV file to be compared
        :return true if the files have equal contents, false otherwise
        """
        df1 = pd.read_csv(csv_file_location1)
        df2 = pd.read_csv(csv_file_location2)
        return df1.equals(df2)

    @staticmethod
    def compare_csv_files_and_clean_up(output_type: OutputType, description, file_name, project_path=None):
        """Compare the file of test results with the file of standard results, and delete the test results file if they
        are equal
        :param output_type type of the output file (link, origin-destination or path)
        :param description root name of the output file
        :param project_path directory of the output file
        :param file_name name of the file of standard results
        :return true if the files have equal contents and the results file has been deleted, false otherwise
        """
        if project_path is None:
            project_path = os.getcwd()
        full_file_name = PlanItHelper.create_full_file_name(output_type, project_path, description, file_name)
        short_file_name = PlanItHelper.create_short_file_name(output_type, project_path, file_name)
        comparison_result = PlanItHelper.compare_csv_files(short_file_name, full_file_name)
        if comparison_result:
            os.remove(full_file_name)
        return comparison_result

    @staticmethod
    def compare_outputs_and_clean_up(description,
                                     time_period_files: List[Tuple[str, str, str]],
                                     project_path=None,
                                     output_types: Tuple[OutputType, ...] = None) -> List[Tuple[OutputType, str]]:
        """Delete the XML file of each output type for each time period, and compare its CSV file with the file of
        standard results, deleting the CSV file when they are equal. All are compared, also after one differs
        :param description root name of the output files
        :param time_period_files the names of each time period's files of standard results: its XML file, its CSV
        file, and its origin-destination CSV file, which origin-destination output is compared with instead
        :param project_path directory of the output files, the current directory when absent
        :param output_types the output types to compare, link, path and origin-destination when absent
        :return each output type and file of standard results the test results differ from, empty when none do
        """
        if output_types is None:
            output_types = (OutputType.LINK, OutputType.PATH, OutputType.OD)
        differing = []
        for xml_file_name, csv_file_name, od_csv_file_name in time_period_files:
            for output_type in output_types:
                PlanItHelper.delete_file(output_type, description, xml_file_name, project_path)
                file_name = od_csv_file_name if output_type is OutputType.OD else csv_file_name
                if not PlanItHelper.compare_csv_files_and_clean_up(output_type, description, file_name, project_path):
                    differing.append((output_type, file_name))
        return differing


class PlanitTestCase(unittest.TestCase):
    """ A test case whose tests share one Planit, its Java gateway started before the first test of the class and
    stopped after the last. Starting the gateway takes about a second, which a class of many small tests otherwise pays
    for each test. A Planit holds a single assignment project, so a class running several assignments makes a Planit
    per test instead
    """

    planit: Planit

    @classmethod
    def setUpClass(cls) -> None:
        cls.planit = Planit()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.planit.force_stop_java()
        gc.collect()

    def converter(self, converter_type: ConverterType):
        """ the converter of the given type
        :param converter_type: of the converter
        :return the converter
        """
        return self.planit.converter_factory.create(converter_type)
