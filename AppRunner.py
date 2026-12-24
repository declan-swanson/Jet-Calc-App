import copy
import numpy
import pandas
import streamlit as st
from DimMath import EngineConfig, run_dim

cfg = EngineConfig()

#layout config
st.set_page_config(layout="wide", initial_sidebar_state="expanded")
st.title("Turbofan Simulator")
column_01, column_02 = st.columns(2, border=True)

with column_01:
    st.header("Input")
    column_11, column_12, column_13 = st.columns(3, border=False)
    with column_11:
        st.subheader("Flight Parameters")
        cfg.altitude = st.radio("Altitude Regime", [1, 2, 3, 4], horizontal=True)
        cfg.airspeed = st.slider("Airspeed (Mach)", 0.0, 2.0, cfg.airspeed, 0.05)
        cfg.throttle = st.slider("Throttle (%)", 0.0, 1.0, cfg.throttle, 0.05)

    with column_12:
        st.subheader("Inlet Specs")
        # cfg.inlet_area_1 = st.number_input("Inlet Area ($m^2$)", 0.001, 10.0, cfg.inlet_area_1)
        cfg.inlet_area_2 = st.number_input("Fan Face Inlet Area ($m^2$)", 0.001, 10.0,
                                           cfg.inlet_area_2)
        cfg.inlet_airspeed_2 = st.number_input("Fan Face Airspeed (Mach)", 0.001, 0.999,
                                               cfg.inlet_airspeed_2)
        cfg.fan_pressure_ratio = st.number_input("Fan Pressure Ratio", 0.001, 5.0,
                                                 cfg.fan_pressure_ratio)

    with column_13:
        st.subheader("Internal Specs")

        cfg.compressor_pressure_ratio = st.number_input("Compressor Pressure Ratio", 0.001,
                                                        value=cfg.compressor_pressure_ratio)
        cfg.bypass_ratio = st.number_input("Bypass Ratio", 0.001, value=cfg.bypass_ratio)
        cfg.max_total_temperature_4 = st.number_input("Maximum Turbine Inlet Temperature (K)",
                                                      0.001, value=cfg.max_total_temperature_4)

    with st.expander("Advanced Parameters"):
        column_21, column_22, column_23 = st.columns(3, border=False)

    with column_21:
        cfg.gamma = st.number_input("Adiabatic Heat Index (Cold)", 0.001, value=cfg.gamma)
        cfg.hot_gamma = st.number_input("Adiabatic Heat Index (Hot)", 0.001, value=cfg.hot_gamma)
        cfg.min_nozzle_area_ratio, cfg.max_nozzle_area_ratio = st.slider("Nozzle Area Ratio Domain",
                                                                         0.1, 3.0, value=(
        cfg.min_nozzle_area_ratio, cfg.max_nozzle_area_ratio), step=0.1)
        cfg.bleed_air_ratio = st.slider("Bleed Air Ratio", 0.001, 1.0, cfg.bleed_air_ratio)
    ##efficiencies
    with column_22:
        st.subheader("Efficiency Values")
        cfg.polytropic_compressor_efficiency = st.slider("Polytropic Compressor Efficiency", 0.001,
                                                         1.0, cfg.polytropic_compressor_efficiency)
        cfg.polytropic_fan_efficiency = st.slider("Polytropic Fan Efficiency", 0.001, 1.0,
                                                  cfg.polytropic_fan_efficiency)
        cfg.polytropic_turbine_efficiency = st.slider("Polytropic Turbine Efficiency", 0.001,
                                                      1.0, cfg.polytropic_turbine_efficiency)
    with column_23:
        st.subheader("Chemical Constants")
        cfg.lower_heating_value = st.number_input("Lower Heating Value of Fuel (J/kg)", 0.001,
                                                  value=cfg.lower_heating_value)
        cfg.specific_heat_air_PLACEHOLDER = st.number_input(
            "Specific Heat of Air at Constant Pressure (J/(kg*K))", 0.001,
            value=cfg.specific_heat_air_PLACEHOLDER)
        cfg.specific_heat_fuel_PLACEHOLDER = st.number_input(
            "Specific Heat of Fuel at Constant Pressure (J/(kg*K))", 0.001,
            value=cfg.specific_heat_fuel_PLACEHOLDER)
        cfg.specific_heat_exhaust_1_PLACEHOLDER = st.number_input(
            "Specific Heat of Exhaust Gas 1 at Constant Pressure (J/(kg*K))", 0.001,
            value=cfg.specific_heat_exhaust_1_PLACEHOLDER)
        cfg.specific_heat_exhaust_2_PLACEHOLDER = st.number_input(
            "Specific Heat of Exhaust Gas 2 at Constant Pressure (J/(kg*K))", 0.001,
            value=cfg.specific_heat_exhaust_2_PLACEHOLDER)
        cfg.specific_gas_constant_air = st.number_input("Specific Gas Constant of Air (J/(kg*K))",
                                                        0.001, value=cfg.specific_gas_constant_air)
        cfg.specific_gas_constant_exhaust = st.number_input("Specific Gas Constant of Exhaust Gas (J/(kg*K))",
                                                            0.001, value=cfg.specific_gas_constant_exhaust)
        cfg.specific_gas_constant_core = st.number_input("Specific Gas Constant of Core Exhaust Gas (J/(kg*K))",
                                                         0.001, value=cfg.specific_gas_constant_core)


#output

#dim_output = run_dim(cfg)

input_options = {
    "Airspeed (Mach)": ("airspeed", 0.0, 2.0),
    "Throttle (%)": ("throttle", 0.1, 1.0),
    #"Altitude": ("altitude", ),
    "Compressor Pressure Ratio": ("compressor_pressure_ratio", 5.0, 40.0),
    "Fan Pressure Ratio": ("fan_pressure_ratio", 1.0, 5.0),
    # "Inlet Area (㎡)": ("inlet_area_1", 0.01, 10.0),
    "Fan Face Inlet Area(㎡)": ("inlet_area_2", 0.01, 10.0),
    "Bypass Ratio": ("bypass_ratio", 0.01, 15.0),
    "Turbine Inlet Temperature (K)": ("max_total_temperature_4", 1200.0, 2100.0)
}

with column_02:
    st.header("Output")
    column_31, column_32 = st.columns(2)
    with column_31:
        graph_input = st.selectbox("Graph x-Axis", input_options)
        input_variable, minimum, maximum, = input_options[graph_input]
        input_min, input_max = st.slider("Graph Domain", minimum, maximum, value=(
            minimum, maximum))
    with column_32:
        graph_output = st.selectbox("Graph y-Axis 1", ["Thrust", "Thrust-Specific Fuel Consumption",
            "Exhaust Velocity", "Nozzle Pressure Ratio", "Air Mass Flow", "Fuel Mass Flow", "Exit Mach",
                                                       "Nozzle Area Ratio",
            "Nozzle Choke Area", "Nozzle Exit Area"], key=1, index=0)

        graph_output_2 = st.selectbox("Graph y-Axis 2", ["Thrust", "Thrust-Specific Fuel Consumption",
            "Exhaust Velocity", "Nozzle Pressure Ratio", "Air Mass Flow",
            "Fuel Mass Flow", "Exit Mach", "Nozzle Area Ratio", "Nozzle Choke Area", "Nozzle Exit Area"],
                                      key=2, index=1)
    graph_resolution = st.slider("Graph Resolution", 1, max_value=100, value=25, step=1)
    test_input_points = numpy.linspace(input_min, input_max, graph_resolution)

    output_values = []
    output_values_2 = []

    for test_input in test_input_points:
        test_cfg = copy.copy(cfg)
        setattr(test_cfg, input_variable, float(test_input))
        try:
            test_output_value = run_dim(test_cfg)
            val_1 = float(test_output_value[graph_output])
            val_2 = float(test_output_value[graph_output_2])
        except Exception:
            val_1 = None
            val_2 = None

        output_values.append(val_1)
        output_values_2.append(val_2)

    graph_data = pandas.DataFrame({graph_input: test_input_points, graph_output: output_values})
    graph_data_2 = pandas.DataFrame({graph_input: test_input_points, graph_output_2: output_values_2})
    column_41, column_42 = st.columns(2)
    with column_41:
        st.line_chart(graph_data, x=graph_input, y=graph_output)
    with column_42:
        st.line_chart(graph_data_2, x=graph_input, y=graph_output_2)
