import gc
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '../..', 'src'))

from planit import *
from test_utils import PlanItHelper

ABSOLUTE_PATH = os.path.dirname(__file__)
ABSOLUTE_PATH_TEST_DATA = os.path.join(ABSOLUTE_PATH, '..', '..', 'testdata')


class TestSuiteAssignment(unittest.TestCase):

    def tearDown(self) -> None:
        # the test's Planit, gone out of scope, stops its Java gateway when collected, so the next test can start one
        gc.collect()

    def run_in_this_folder(self) -> None:
        """ make the folder of this suite the current folder until the test ends, also when it fails: a test giving no
        project path runs on the project in this folder
        """
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(ABSOLUTE_PATH)

    def test_assignment_component_enums_name_java_classes(self):
        """ every assignment component enum that Python passes to Java names its class, so a typo in one fails here
        rather than when a user chooses it
        """
        plan_it = Planit()
        jvm = GatewayState.python_2_java_gateway.jvm
        for enum_type in [TrafficAssignment, PhysicalCost, VirtualCost, Smoothing, GapFunction, OutputFormatter]:
            for member in enum_type:
                try:
                    jvm.java.lang.Class.forName(member.value)
                except Exception:
                    self.fail("%s.%s names no Java class: %s" % (enum_type.__name__, member.name, member.value))

        # and the components whose class name was wrong can be chosen on an assignment, and configured
        assignment_project = plan_it.project()
        assignment_project.set(TrafficAssignment.TRADITIONAL_STATIC)
        assignment_project.assignment.set(VirtualCost.SPEED)
        assignment_project.assignment.virtual_cost.set_connectoid_speed(50.0)
        assignment_project.assignment.set(GapFunction.LINK_BASED_RELATIVE)

    def test_explanatory_report_zero_outputs(self):
        self.run_in_this_folder()

        project_path = os.path.join(ABSOLUTE_PATH_TEST_DATA, 'explanatory', 'reportZeroOutputs')
        plan_it = Planit()
        assignment_project = plan_it.create_project(project_path)

        description = "explanatory"
        csv_file_name = "Time_Period_1_2.csv"
        od_csv_file_name = "Time_Period_1_1.csv"
        xml_file_name = "Time_Period_1.xml"
        max_iterations = 500
        epsilon = 0.0000000001

        PlanItHelper.run_test_with_zero_flow_outputs(assignment_project, max_iterations, epsilon, description, 1,
                                                     project_path)

        self.assertEqual([], PlanItHelper.compare_outputs_and_clean_up(
            description, [(xml_file_name, csv_file_name, od_csv_file_name)], project_path))

    def test_explanatory_with_memory_output(self):
        # Explanatory unit test, which saves results to memory only and not to file, to test contents of memory
        # output formatter are correct

        self.run_in_this_folder()

        print("Running test_explanatory with results only stored in memory")
        description = "explanatory"
        max_iterations = 2
        epsilon = 0.001
        plan_it = Planit()
        assignment_project = plan_it.project()

        PlanItHelper.run_test(assignment_project, max_iterations, epsilon, description, 1, deactivate_file_output=True)

        mode_xml_id = "1"
        time_period_xml_id = "0"

        flow_position = assignment_project.memory.get_position_of_output_value_property(OutputType.LINK,
                                                                                        OutputProperty.FLOW)
        cost_position = assignment_project.memory.get_position_of_output_value_property(
            OutputType.LINK, OutputProperty.LINK_SEGMENT_COST)
        speed_position = assignment_project.memory.get_position_of_output_value_property(
            OutputType.LINK, OutputProperty.CALCULATED_SPEED)

        memory_output_iterator_link = assignment_project.memory.iterator(mode_xml_id, time_period_xml_id,
                                                                         max_iterations, OutputType.LINK)
        while memory_output_iterator_link.has_next():
            memory_output_iterator_link.next()
            keys = memory_output_iterator_link.get_keys()
            values = memory_output_iterator_link.get_values()
            self.assertEqual(values[flow_position], 1)
            self.assertTrue(math.isclose(values[cost_position], 10, rel_tol=0.001))

        path_position = assignment_project.memory.get_position_of_output_value_property(OutputType.PATH,
                                                                                        OutputProperty.PATH_STRING)
        key1_position = assignment_project.memory.get_position_of_output_key_property(OutputType.PATH,
                                                                                      OutputProperty.ORIGIN_ZONE_XML_ID)
        key2_position = assignment_project.memory.get_position_of_output_key_property(
            OutputType.PATH, OutputProperty.DESTINATION_ZONE_XML_ID)
        memory_output_iterator_path = assignment_project.memory.iterator(mode_xml_id, time_period_xml_id,
                                                                         max_iterations, OutputType.PATH)
        while memory_output_iterator_path.has_next():
            memory_output_iterator_path.next()
            keys = memory_output_iterator_path.get_keys()
            self.assertTrue(keys[key1_position] in ["1", "2"])
            self.assertTrue(keys[key2_position] in ["1", "2"])
            values = memory_output_iterator_path.get_values()
            value = values[path_position]
            if (keys[key1_position] == "1") and (keys[key2_position] == "2"):
                self.assertEqual(value, "[1,2]")
            else:
                self.assertEqual(value, "")

        od_position = assignment_project.memory.get_position_of_output_value_property(OutputType.OD,
                                                                                      OutputProperty.OD_COST)
        key1_position = assignment_project.memory.get_position_of_output_key_property(OutputType.OD,
                                                                                      OutputProperty.ORIGIN_ZONE_XML_ID)
        key2_position = assignment_project.memory.get_position_of_output_key_property(
            OutputType.OD, OutputProperty.DESTINATION_ZONE_XML_ID)
        memory_output_iterator_od = assignment_project.memory.iterator(mode_xml_id, time_period_xml_id,
                                                                       max_iterations - 1, OutputType.OD)
        while memory_output_iterator_od.has_next():
            memory_output_iterator_od.next()
            keys = memory_output_iterator_od.get_keys()
            self.assertTrue(keys[key1_position] in ["1", "2"])
            self.assertTrue(keys[key2_position] in ["1", "2"])
            values = memory_output_iterator_od.get_values()
            value = values[od_position]
            if ((keys[key1_position] == "1") and (keys[key2_position] == "2")):
                self.assertEqual(value, 10)
            else:
                self.assertEqual(value, "")

    def test_explanatory(self):
        # corresponds to testExplanatory() in Java

        print("Running test_explanatory with default project path")
        description = "explanatory"
        csv_file_name = "Time_Period_1_2.csv"
        od_csv_file_name = "Time_Period_1_1.csv"
        xml_file_name = "Time_Period_1.xml"
        max_iterations = 500
        epsilon = 0.001

        self.run_in_this_folder()

        plan_it = Planit()
        assignment_project = plan_it.project()
        PlanItHelper.run_test(assignment_project, max_iterations, epsilon, description, 1)

        self.assertEqual([], PlanItHelper.compare_outputs_and_clean_up(
            description, [(xml_file_name, csv_file_name, od_csv_file_name)]))

    def test_explanatory_without_activating_outputs(self):
        # Explanatory unit test, which does not activate the output type configurations directly, but relies on the
        # code to do this automatically (corresponds to testExplanatory() in Java) Includes test that OD csv output
        # file has not been created, since this OutputType.OD was deactivated

        self.run_in_this_folder()

        print("Running test_explanatory with default project path")
        description = "explanatory"
        csv_file_name = "Time_Period_1_2.csv"
        od_csv_file_name = "Time_Period_1_1.csv"
        xml_file_name = "Time_Period_1.xml"
        max_iterations = 500
        epsilon = 0.001
        plan_it = Planit()
        assignment_project = plan_it.project()
        PlanItHelper.run_test_without_activating_outputs(assignment_project, max_iterations, epsilon, description, 1)

        output_type = OutputType.OD
        output_type_instance = GatewayState.python_2_java_gateway.entry_point.createEnum(output_type.java_class_name(),
                                                                                         output_type.value)
        self.assertTrue(assignment_project.assignment.is_output_type_active(output_type_instance))
        assignment_project.assignment.deactivate_output(OutputType.OD)
        self.assertFalse(assignment_project.assignment.is_output_type_active(output_type_instance))
        self.assertEqual([], PlanItHelper.compare_outputs_and_clean_up(
            description, [(xml_file_name, csv_file_name, od_csv_file_name)],
            output_types=(OutputType.LINK, OutputType.PATH)))
        project_path = os.getcwd()
        od_file_name = PlanItHelper.create_full_file_name(OutputType.OD, project_path, description, od_csv_file_name)
        self.assertFalse(os.path.exists(od_file_name))

    def test_2_SIMO_MISO_route_choice_single_mode_with_initial_costs_and_one_iteration_and_three_time_periods(self):
        # corresponds to
        # test_2_SIMO_MISO_route_choice_single_mode_with_initial_costs_and_one_iteration_and_three_time_periods() in
        # Java)

        print("Running test_2_SIMO_MISO_route_choice_single_mode_with_initial_costs_and_one_iteration_and_"
              "three_time_periods")
        project_path = os.path.join(ABSOLUTE_PATH_TEST_DATA, 'route_choice', 'xml',
                                    'SIMOMISOrouteChoiceInitialCostsOneIterationThreeTimePeriods')
        plan_it = Planit()
        assignment_project = plan_it.create_project(project_path)

        description = "test2initialCostsOneIterationThreeTimePeriods"
        csv_file_name1 = "Time_Period_1_1.csv"
        od_csv_file_name1 = "Time_Period_1_0.csv"
        csv_file_name2 = "Time_Period_2_1.csv"
        od_csv_file_name2 = "Time_Period_2_0.csv"
        csv_file_name3 = "Time_Period_3_1.csv"
        od_csv_file_name3 = "Time_Period_3_0.csv"
        xml_file_name1 = "Time_Period_1.xml"
        xml_file_name2 = "Time_Period_2.xml"
        xml_file_name3 = "Time_Period_3.xml"
        max_iterations = 1
        timePeriod0XmlId = "0"
        timePeriod1XmlId = "1"
        timePeriod2XmlId = "2"
        epsilon = 0.001

        assignment_project.initial_cost.set(
            os.path.join(project_path, "initial_link_segment_costs_time_period_1.csv"), timePeriod0XmlId)
        assignment_project.initial_cost.set(
            os.path.join(project_path, "initial_link_segment_costs_time_period_2.csv"), timePeriod1XmlId)
        assignment_project.initial_cost.set(
            os.path.join(project_path, "initial_link_segment_costs_time_period_3.csv"), timePeriod2XmlId)

        PlanItHelper.run_test(assignment_project, max_iterations, epsilon, description, 1, project_path)

        self.assertEqual([], PlanItHelper.compare_outputs_and_clean_up(
            description, [(xml_file_name1, csv_file_name1, od_csv_file_name1),
                          (xml_file_name2, csv_file_name2, od_csv_file_name2),
                          (xml_file_name3, csv_file_name3, od_csv_file_name3)], project_path))

    def test_5_SIMO_MISO_route_choice_two_modes(self):
        # corresponds to test_5_SIMO_MISO_route_choice_two_modes() in Java

        # prep
        project_path = os.path.join(ABSOLUTE_PATH_TEST_DATA, 'route_choice', 'xml', 'SIMOMISOrouteChoiceTwoModes')
        description = "testRouteChoice5"
        csv_file_name = "Time_Period_1_500.csv"
        od_csv_file_name = "Time_Period_1_499.csv"
        xml_file_name = "Time_Period_1.xml"
        max_iterations = 500
        epsilon = 0.0000000001
        output_type_configuration_option = 1

        plan_it = Planit()
        assignment_project = plan_it.create_project(project_path)

        # setup
        assignment_project.set(TrafficAssignment.TRADITIONAL_STATIC)
        assignment_project.assignment.physical_cost.set_default_parameters(0.8, 4.5, "2", "1")

        assignment_project.assignment.output_configuration.set_persist_only_final_Iteration(True)
        assignment_project.assignment.activate_output(OutputType.LINK)
        assignment_project.assignment.link_configuration.remove(OutputProperty.TIME_PERIOD_XML_ID)
        assignment_project.assignment.link_configuration.remove(OutputProperty.TIME_PERIOD_ID)
        assignment_project.assignment.link_configuration.remove(OutputProperty.MAXIMUM_SPEED)

        assignment_project.assignment.activate_output(OutputType.OD)
        assignment_project.assignment.od_configuration.deactivate(SkimSubOutputType.NONE)
        assignment_project.assignment.od_configuration.remove(OutputProperty.TIME_PERIOD_XML_ID)
        assignment_project.assignment.od_configuration.remove(OutputProperty.RUN_ID)
        assignment_project.assignment.activate_output(OutputType.PATH)
        assignment_project.assignment.path_configuration.set_path_id_type(PathIdType.NODE_XML_ID)
        assignment_project.assignment.gap_function.stop_criterion.set_max_iterations(max_iterations)
        assignment_project.assignment.gap_function.stop_criterion.set_epsilon(epsilon)

        # test log settings option
        assignment_project.assignment.set_log_settings(False)
        assignment_project.assignment.set_log_settings(True)

        # change desired units to veh/h
        assignment_project.assignment.link_configuration.override_output_property_units(OutputProperty.FLOW,
                                                                                        [UnitType.VEH], [UnitType.HOUR])

        assignment_project.output.set_xml_name_root(description)
        assignment_project.output.set_csv_name_root(description)
        assignment_project.output.set_output_directory(project_path)
        assignment_project.run()

        # compare
        self.assertEqual([], PlanItHelper.compare_outputs_and_clean_up(
            description, [(xml_file_name, csv_file_name, od_csv_file_name)], project_path))

    def test_2_SIMO_MISO_route_choice_single_mode_with_initial_costs_and_500_iterations(self):
        # Unit test for route 2 with initial costs and 500 iterations (corresponds to
        # test_2_SIMO_MISO_route_choice_single_mode_with_initial_costs_and_500_iterations() in Java)

        project_path = os.path.join(ABSOLUTE_PATH_TEST_DATA, 'route_choice', 'xml',
                                    'SIMOMISOrouteChoiceSingleModeWithInitialCosts500Iterations')
        description = "testRouteChoice2initialCosts"
        csv_file_name = "Time_Period_1_500.csv"
        od_csv_file_name = "Time_Period_1_499.csv"
        xml_file_name = "Time_Period_1.xml"
        max_iterations = 500
        epsilon = 0.0000000001

        plan_it = Planit()
        assignment_project = plan_it.create_project(project_path)
        assignment_project.initial_cost.set(
            os.path.join(project_path, "initial_link_segment_costs.csv"))

        PlanItHelper.run_test(assignment_project, max_iterations, epsilon, description, 1, project_path)

        self.assertEqual([], PlanItHelper.compare_outputs_and_clean_up(
            description, [(xml_file_name, csv_file_name, od_csv_file_name)], project_path))

    def test_4_bi_directional_links_route_choice_single_mode_with_two_time_periods(self):
        # corresponds to test_4_bi_directional_links_route_choice_single_mode_with_two_time_periods() in Java

        print("Running test_route_choice_compare_with_OmniTRANS4_using_two_time_periods")
        project_path = os.path.join(ABSOLUTE_PATH_TEST_DATA, 'route_choice', 'xml',
                                    'biDirectionalLinksRouteChoiceSingleModeWithTwoTimePeriods')
        description = "testRouteChoice42"
        csv_file_name1 = "Time_Period_1_500.csv"
        od_csv_file_name1 = "Time_Period_1_499.csv"
        csv_file_name2 = "Time_Period_2_500.csv"
        od_csv_file_name2 = "Time_Period_2_499.csv"
        xml_file_name1 = "Time_Period_1.xml"
        xml_file_name2 = "Time_Period_2.xml"
        max_iterations = 500
        epsilon = 0.0

        plan_it = Planit()
        assignment_project = plan_it.create_project(project_path)
        PlanItHelper.run_test(assignment_project, max_iterations, epsilon, description, 1, project_path)

        self.assertEqual([], PlanItHelper.compare_outputs_and_clean_up(
            description, [(xml_file_name1, csv_file_name1, od_csv_file_name1),
                          (xml_file_name2, csv_file_name2, od_csv_file_name2)], project_path))

    def test_mode_test(self):
        # corresponds to test_mode_test() in Java

        project_path = os.path.join(ABSOLUTE_PATH_TEST_DATA, 'mode_test', 'xml', 'simple')
        description = "mode_test"
        csv_file_name = "Time_Period_1_2.csv"
        od_csv_file_name = "Time_Period_1_1.csv"
        xml_file_name = "Time_Period_1.xml"
        max_iterations = 2
        epsilon = 0.0000000001

        plan_it = Planit()
        assignment_project = plan_it.create_project(project_path)

        # setup
        assignment_project.set(TrafficAssignment.TRADITIONAL_STATIC)
        assignment_project.assignment.set(GapFunction.LINK_BASED_RELATIVE)
        assignment_project.assignment.output_configuration.set_persist_only_final_Iteration(True)
        assignment_project.assignment.activate_output(OutputType.LINK)
        assignment_project.assignment.link_configuration.remove(OutputProperty.TIME_PERIOD_XML_ID)
        assignment_project.assignment.link_configuration.remove(OutputProperty.TIME_PERIOD_ID)
        assignment_project.assignment.link_configuration.remove(OutputProperty.MAXIMUM_SPEED)

        assignment_project.assignment.activate_output(OutputType.OD)
        assignment_project.assignment.od_configuration.deactivate(SkimSubOutputType.NONE)
        assignment_project.assignment.od_configuration.remove(OutputProperty.TIME_PERIOD_XML_ID)
        assignment_project.assignment.od_configuration.remove(OutputProperty.RUN_ID)
        assignment_project.assignment.activate_output(OutputType.PATH)
        assignment_project.assignment.path_configuration.set_path_id_type(PathIdType.NODE_XML_ID)
        assignment_project.assignment.gap_function.stop_criterion.set_max_iterations(max_iterations)
        assignment_project.assignment.gap_function.stop_criterion.set_epsilon(epsilon)

        assignment_project.output.set_xml_name_root(description)
        assignment_project.output.set_csv_name_root(description)
        assignment_project.output.set_output_directory(project_path)

        assignment_project.assignment.physical_cost.set_default_parameters(0.8, 4.5, "1", "1")
        link_segment_xml_id = "3"
        mode_xml_id = "1"
        assignment_project.assignment.physical_cost.set_parameters(1.0, 5.0, mode_xml_id, link_segment_xml_id)

        assignment_project.run()

        # tests
        self.assertEqual([], PlanItHelper.compare_outputs_and_clean_up(
            description, [(xml_file_name, csv_file_name, od_csv_file_name)], project_path))

    def test_basic_shortest_path_algorithm_a_to_c(self):
        # corresponds to test_basic_shortest_path_algorithm_a_to_c() in Java)

        print("Running test_basic_shortest_path_algorithm_a_to_c")
        project_path = os.path.join(ABSOLUTE_PATH_TEST_DATA, 'basicShortestPathAlgorithm', 'xml', 'AtoC')

        description = "testBasic2"
        csv_file_name = "Time_Period_1_2.csv"
        od_csv_file_name = "Time_Period_1_1.csv"
        xml_file_name = "Time_Period_1.xml"
        max_iterations = 500
        epsilon = 0.001

        plan_it = Planit()
        assignment_project = plan_it.create_project(project_path)
        PlanItHelper.run_test(assignment_project, max_iterations, epsilon, description, 1, project_path)

        self.assertEqual([], PlanItHelper.compare_outputs_and_clean_up(
            description, [(xml_file_name, csv_file_name, od_csv_file_name)], project_path))

    def test_basic_shortest_path_algorithm_a_to_d(self):
        # corresponds to test_basic_shortest_path_algorithm_a_to_d() in Java

        print("Running test_basic_shortes_path_algorithm_a_to_d")
        project_path = os.path.join(ABSOLUTE_PATH_TEST_DATA, 'basicShortestPathAlgorithm', 'xml', 'AtoD')
        description = "testBasic3"
        csv_file_name = "Time_Period_1_2.csv"
        od_csv_file_name = "Time_Period_1_1.csv"
        xml_file_name = "Time_Period_1.xml"
        max_iterations = 500
        epsilon = 0.001

        plan_it = Planit()
        assignment_project = plan_it.create_project(project_path)
        PlanItHelper.run_test(assignment_project, max_iterations, epsilon, description, 1, project_path)

        self.assertEqual([], PlanItHelper.compare_outputs_and_clean_up(
            description, [(xml_file_name, csv_file_name, od_csv_file_name)], project_path))

    def test_basic_shortest_path_algorithm_three_time_periods(self):
        # corresponds to test_basic_shortest_path_algorithm_three_time_periods() in Java)

        print("Running test_basic_three_time_periods")
        project_path = os.path.join(ABSOLUTE_PATH_TEST_DATA, 'basicShortestPathAlgorithm', 'xml', 'ThreeTimePeriods')
        description = "testBasic13"
        csv_file_name1 = "Time_Period_1_2.csv"
        csv_file_name2 = "Time_Period_2_2.csv"
        csv_file_name3 = "Time_Period_3_2.csv"
        od_csv_file_name1 = "Time_Period_1_1.csv"
        od_csv_file_name2 = "Time_Period_2_1.csv"
        od_csv_file_name3 = "Time_Period_3_1.csv"
        xml_file_name1 = "Time_Period_1.xml"
        xml_file_name2 = "Time_Period_2.xml"
        xml_file_name3 = "Time_Period_3.xml"
        max_iterations = 500
        epsilon = 0.001

        plan_it = Planit()
        assignment_project = plan_it.create_project(project_path)
        PlanItHelper.run_test(assignment_project, max_iterations, epsilon, description, 1, project_path)

        self.assertEqual([], PlanItHelper.compare_outputs_and_clean_up(
            description, [(xml_file_name1, csv_file_name1, od_csv_file_name1),
                          (xml_file_name2, csv_file_name2, od_csv_file_name2),
                          (xml_file_name3, csv_file_name3, od_csv_file_name3)], project_path))


if __name__ == '__main__':
    unittest.main()
