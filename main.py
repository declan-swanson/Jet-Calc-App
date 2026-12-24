# to do:
#   - define ambient temp and pressure as function of altitude
#   - define gammas (adiabatic heat indices) of air and varying concentrations of exhaust as functions of temperature
#       - define specific heats as functions of those gammas
#   - limit domains
#   - fix complex number error
#   - create ui
#       - sliders
#       - graphs
# debug:
# area nozzle directions
# mixer pressure matching

import math
import sys
import scipy.optimize

# minimum required ver.
MIN_PYTHON = (3, 12)

if sys.version_info < MIN_PYTHON:
    sys.exit(f"Python {'.'.join(map(str, MIN_PYTHON))} or higher is required")

altitude = 1

if altitude == 1:  # 0 m
    static_temperature_0 = 288.15  # K - 119784
    static_pressure_0    = 101325  # Pa
elif altitude == 2:  # 5000 m
    static_temperature_0 = 256.15  # K - 68752
    static_pressure_0    = 54041  # Pa
elif altitude == 3:  # 10000 m
    static_temperature_0 = 223.15  # K - 36463
    static_pressure_0    = 26482  # Pa
elif altitude == 4:  # 15000 m
    static_temperature_0 = 217.15  # K - 16802
    static_pressure_0    = 11997  # Pa

# flight regime:
airspeed               = 1.8       # mach; 0-2.25
throttle               = 1.0       # between 0-1; inaccurate due to nonlinear CPR scaling
altitude               = 0         # meters
#static_temperature_0   = 288.15    # K
#static_pressure_0      = 103325    # Pa

# inlet specifications
inlet_area_1           = 0.67      # m^2
inlet_area_2           = 0.63      # m^2
inlet_airspeed_2       = 0.50      # mach; between 0.40-0.60

# ratios
fan_pressure_ratio        = 4
compressor_pressure_ratio = 8.75
bypass_ratio              = 0.3
max_nozzle_area_ratio     = 1.5
min_nozzle_area_ratio     = 1

# efficiences
polytropic_compressor_efficiency   = 0.89
polytropic_fan_efficiency          = 0.90
polytropic_turbine_efficiency      = 0.89
bleed_air_ratio                    = 0.08      # 0.05-0.15

# chemical constants
lower_heating_value                            = 43e6       # J/kg - jet fuel
max_total_temperature_4                        = 2000       # K; max turbine inlet temperature
specific_heat_air_PLACEHOLDER                  = 1025       # J/(kg*K)
specific_heat_fuel_PLACEHOLDER                 = 2000       # J/(kg*K)
specific_heat_exhaust_1_PLACEHOLDER            = 1250       # J/(kg*K)
specific_heat_exhaust_2_PLACEHOLDER            = 1150       # J/(kg*K)
# ambient_specific_heat_at_constant_pressure   = 1005       # J/(kg*K)
# core_specific_heat_at_constant_pressure      = 1030       # J/(kg*K)
# exhaust_specific_heat_at_constant_pressure   = 1005       # J/(kg*K)
gamma                                          = 1.4        # adiabatic heat index
hot_gamma                                      = 1.33       # adiabatic heat index
specific_gas_constant_air                      = 287.053    # J/(kg * K)
specific_gas_constant_exhaust                  = 288.4      # J/(kg * K)
specific_gas_constant_core                     = 288.7      # J/(kg * K)

# initial functions
def velocity(mach, heat_index, specific_gas_constant, static_temperature):
    return mach * pow((heat_index * static_temperature * specific_gas_constant), 0.5)

ambient_local_speed_of_sound = (
    velocity(1, gamma, specific_gas_constant_air, static_temperature_0))
print(f"Ambient local speed of sound: {ambient_local_speed_of_sound}")

def static_t(total_temperature, heat_index, mach):
    return total_temperature / ( 1 + ((heat_index - 1)/2) * pow(mach, 2))

if 1 < airspeed < 5:
  inlet_total_pressure_recovery_efficiency = 1 - 0.075 * pow((airspeed - 1), 1.35)      # F(airspeed - mach)
else:
  inlet_total_pressure_recovery_efficiency = 1   # F(airspeed - mach)
print(f"Inlet total pressure recovery efficiency: {inlet_total_pressure_recovery_efficiency}")

# Total ambient conditions
total_temperature_0 = static_temperature_0 * ( 1 + ((gamma - 1)/2) * pow(airspeed, 2))
print(f"Total temperature (0): {total_temperature_0}")

total_pressure_0 = static_pressure_0 * pow(1 + ((gamma - 1) / 2) * pow(airspeed, 2), (gamma/(gamma - 1)))
print(f"Total pressure (0): {total_pressure_0}")

overall_pressure_ratio  = fan_pressure_ratio * compressor_pressure_ratio
print(f"OPR: {overall_pressure_ratio}")

# Intake conditions
mass_flow_1 = (
        inlet_area_1 * pow(gamma/specific_gas_constant_air, 0.5)
        * (total_pressure_0 / pow(total_temperature_0, 0.5))
        * (airspeed * pow((1 + (((gamma - 1) / 2) * pow(airspeed, 2))), (-(gamma + 1)/(2 * (gamma - 1)))))
    )
print(f"Mass flow (1): {mass_flow_1}")

total_pressure_1 = inlet_total_pressure_recovery_efficiency * total_pressure_0
print(f"Total pressure (1): {total_pressure_1}")

total_pressure_2 = total_pressure_1
print(f"Total pressure (2): {total_pressure_2}")

static_pressure_2 = (
        total_pressure_2 / pow(1 + ((gamma - 1)/2) *
        pow(inlet_airspeed_2, 2), (gamma/(gamma - 1))))
print(f"Static pressure (2): {static_pressure_2}")

total_temperature_2 = total_temperature_1 = total_temperature_0
print(f"Total temperature (2): {total_temperature_2}")

static_temperature_2 = static_t(total_temperature_2, gamma, inlet_airspeed_2)
print(f"Static temperature (2): {static_temperature_2}")

static_density_2 = static_pressure_2 / (specific_gas_constant_air * static_temperature_2)
print(f"Static density 2: {static_density_2}")

mass_flow_2 = (
        static_density_2 * inlet_area_2 *
        velocity(inlet_airspeed_2, gamma, specific_gas_constant_air, static_temperature_2)
    )
print(f"Mass flow 2: {mass_flow_2}")

# fan compression
total_temperature_29 = (
        total_temperature_2 *
        pow(fan_pressure_ratio, ((gamma - 1) / (gamma * polytropic_fan_efficiency)))
    )
print(f"Total temperature (29): {total_temperature_29}")

fan_power = (
        mass_flow_2 * specific_heat_air_PLACEHOLDER *
        (total_temperature_29 - total_temperature_2)
    )
print(f"fan total temperature delta: {total_temperature_29 - total_temperature_2}")
print(f"fan power: {fan_power}")

total_pressure_29 = fan_pressure_ratio * total_pressure_2
print(f"Total pressure (29): {total_pressure_29}")

# defining mass flow split
core_mass_flow_3 = mass_flow_2 / (bypass_ratio + 1)
print(f"core mass flow 3: {core_mass_flow_3}")

bypass_mass_flow = mass_flow_2 - core_mass_flow_3
print(f"bypass mass flow: {bypass_mass_flow}")

# bypass duct conditions
total_temperature_bypass = total_temperature_29
print(f"Total temperature bypass (29): {total_temperature_bypass}")

total_pressure_bypass = total_pressure_29
print(f"Total pressure bypass (29): {total_pressure_bypass}")

# compressor stages
total_temperature_3 = (
        total_temperature_29 * pow(compressor_pressure_ratio,
        ((gamma - 1) / (gamma * polytropic_compressor_efficiency)))
    )
print(f"Total temperature (3): {total_temperature_3}")

compressor_power = (
        core_mass_flow_3 * specific_heat_air_PLACEHOLDER *
        (total_temperature_3 - total_temperature_29)
    )
print(f"compressor total temperature delta: {total_temperature_3 - total_temperature_29}")
print(f"compressor power: {compressor_power}")

total_pressure_3 = compressor_pressure_ratio * total_pressure_29
print(f"Total pressure (3): {total_pressure_3}")

# bleed air split
combustor_mass_flow_38 = (1 - bleed_air_ratio) * core_mass_flow_3
cooling_mass_flow_39 = bleed_air_ratio * core_mass_flow_3

# combustion
total_pressure_4 = 0.96 * total_pressure_3
print(f"total pressure 4: {total_pressure_4}")

ideal_fuel_to_air_ratio = (
        ((specific_heat_exhaust_1_PLACEHOLDER * max_total_temperature_4) -
        (specific_heat_air_PLACEHOLDER * total_temperature_3)) /
        (lower_heating_value -
        (specific_heat_exhaust_1_PLACEHOLDER * max_total_temperature_4))
    )
print(f"ideal fuel to air ratio: {ideal_fuel_to_air_ratio}")

ideal_mass_flow_fuel = combustor_mass_flow_38 * ideal_fuel_to_air_ratio
print(f"ideal fuel mass flow: {ideal_mass_flow_fuel}")

mass_flow_fuel = ideal_mass_flow_fuel * throttle
print(f"fuel mass flow: {mass_flow_fuel}")

fuel_to_air_ratio = mass_flow_fuel / combustor_mass_flow_38
print(f"fuel to air ratio: {fuel_to_air_ratio}")

total_temperature_4 = (
        ((fuel_to_air_ratio * lower_heating_value) + (specific_heat_air_PLACEHOLDER * total_temperature_3))
        / ((1 + fuel_to_air_ratio) * specific_heat_exhaust_1_PLACEHOLDER)
    )
print(f"total temperature 4: {total_temperature_4}")

mass_flow_4 = combustor_mass_flow_38 + cooling_mass_flow_39 + mass_flow_fuel
print(f"mass flow 4: {mass_flow_4}")

total_temperature_41 = (
        (((combustor_mass_flow_38 + mass_flow_fuel) * specific_heat_exhaust_1_PLACEHOLDER * total_temperature_4)
        + (cooling_mass_flow_39 * specific_heat_air_PLACEHOLDER * total_temperature_3))
        / (mass_flow_4 * specific_heat_exhaust_1_PLACEHOLDER)
    )

# turbine energy extraction
turbine_power = fan_power + compressor_power
print(f"turbine power: {turbine_power}")

total_temperature_5 = (
        total_temperature_41 - (turbine_power /
        (mass_flow_4 * specific_heat_exhaust_1_PLACEHOLDER))
    )
print(f"total temperature 5: {total_temperature_5}")

total_pressure_5 = (
        total_pressure_4 * pow((total_temperature_5 / total_temperature_41),
        hot_gamma / (polytropic_turbine_efficiency * (hot_gamma - 1)))
    )
print(f"total pressure 5: {total_pressure_5}")
print(f"LPT/bypass mixing pressure ratio: {total_pressure_5 / total_pressure_bypass}")

# mixing
mass_flow_7 = bypass_mass_flow + mass_flow_4
print(f"mass flow 7: {mass_flow_7}")

total_temperature_7 = (
        ((mass_flow_4 * specific_heat_exhaust_1_PLACEHOLDER * total_temperature_5) +
        (bypass_mass_flow * specific_heat_air_PLACEHOLDER * total_temperature_29)) /
        (mass_flow_7 * specific_heat_exhaust_2_PLACEHOLDER)
    )
print(f"total temperature 7: {total_temperature_7}")

total_pressure_7 = (
    ((mass_flow_4 * total_pressure_5) + (bypass_mass_flow * total_pressure_bypass)) / mass_flow_7
    )
print(f"total pressure 7: {total_pressure_7}")
print(f"engine pressure delta: {total_pressure_7 - total_pressure_0}")
print(f"engine temperature delta: {total_temperature_7 - total_temperature_0}")

# nozzle
critical_pressure_ratio = pow((hot_gamma + 1) / 2, hot_gamma / (hot_gamma - 1))
print(f"critical pressure ratio: {critical_pressure_ratio}")

nozzle_pressure_ratio = total_pressure_7 / static_pressure_0
print(f"nozzle pressure ratio: {nozzle_pressure_ratio}")

if (nozzle_pressure_ratio > critical_pressure_ratio):
    choked_throat = True
else:
    choked_throat = False
print(f"choked throat: {choked_throat}")

if (choked_throat):
    inlet_area_8 = (
            (mass_flow_7 / total_pressure_7) * pow((specific_gas_constant_exhaust *
            total_temperature_7) / hot_gamma, 0.5) * pow((hot_gamma + 1) / 2, (hot_gamma + 1) / (2 * (hot_gamma - 1)))
        )
    print(f"inlet area 8: {inlet_area_8}")

    exit_mach_9 = (
            pow((2 / (hot_gamma - 1)) * (pow(total_pressure_7 / static_pressure_0,
            (hot_gamma - 1) / hot_gamma) - 1), 0.5)
        )
    print(f"exit mach (9): {exit_mach_9}")

    exit_area_9 = (
            (inlet_area_8 / exit_mach_9) * pow((2 / (hot_gamma + 1)) * (1 + (pow(exit_mach_9, 2) *
            ((hot_gamma - 1) / 2))), (hot_gamma + 1) / (2 * (hot_gamma - 1)))
        )
    print(f"exit area 9: {exit_area_9}")

    nozzle_area_ratio = exit_area_9 / inlet_area_8
    print(f"nozzle area ratio: {nozzle_area_ratio}")

    if (nozzle_area_ratio > max_nozzle_area_ratio):
        nozzle_area_ratio = max_nozzle_area_ratio
    if (nozzle_area_ratio < min_nozzle_area_ratio):
        nozzle_area_ratio = min_nozzle_area_ratio
    print(f"nozzle area ratio: {nozzle_area_ratio}")

    exit_area_9 = nozzle_area_ratio * inlet_area_8
    print(f"exit area 9: {exit_area_9}")

    exit_mach_9 = scipy.optimize.brentq(
            lambda m: ((1 / m) * pow((2 / (hot_gamma + 1)) * (1 + (pow(m, 2) *
            ((hot_gamma - 1) / 2))), (hot_gamma + 1) / (2 * (hot_gamma - 1)))
            - (exit_area_9 / inlet_area_8)), 1.000001, 15
        )
    print(f"exit mach (9): {exit_mach_9}")

    static_pressure_9 = (
            total_pressure_7 / pow(1 + (pow(exit_mach_9, 2) * (hot_gamma - 1))
            / 2, hot_gamma / (hot_gamma - 1))
        )
    print(f"static pressure 9: {static_pressure_9}")

else:
    static_pressure_9 = static_pressure_0
    nozzle_area_ratio = 1
    inlet_area_8 = 1
    print(f"inlet area 8: {inlet_area_8}")

    exit_area_9 = 1
    print(f"exit area 9: {exit_area_9}")

    exit_mach_9 = (
        pow((2 / (hot_gamma - 1)) * (pow(total_pressure_7 / static_pressure_0,
        (hot_gamma - 1) / hot_gamma) - 1), 0.5)
    )
    print(f"exit mach (9): {exit_mach_9}")

static_temperature_7 = static_t(total_temperature_7, hot_gamma, exit_mach_9)
print(f"static temperature 7: {static_temperature_7}")

# final calculations
exhaust_velocity = velocity(exit_mach_9, hot_gamma, specific_gas_constant_exhaust, static_temperature_7)
print(f"exhaust velocity: {exhaust_velocity}")

momentum_thrust = mass_flow_7 * exhaust_velocity
print(f"momentum thrust: {momentum_thrust}")

ram_drag = mass_flow_2 * velocity(airspeed, gamma, specific_gas_constant_air, static_temperature_0)
print(f"ram drag: {ram_drag}")

pressure_thrust = exit_area_9 * (static_pressure_9 - static_pressure_0)
print(f"pressure thrust: {pressure_thrust}")

thrust = (
        momentum_thrust - ram_drag +
        (exit_area_9 * (static_pressure_9 - static_pressure_0))
    )
print(f"thrust: {thrust}")

TSFC = 1000000 * mass_flow_fuel / thrust
print(f"TSFC: {TSFC} g/kN/s")
