from ui.common import *
from Core.helper import safe_float
import traceback


def process_wind_data(self, rws1, rws2, rwd1, rwd2,
                      log_speed, sog_speed,
                      heading, cog_speed):
    try:
        sensor_mode = getattr(
            self, "sensor_selection", "AUTO"
        ).upper()

        sensor_selected = getattr(
            self, "sensor_selected", "PORT"
        ).upper()

        # -----------------------------------------------
        # SAFE CONVERSION
        # -----------------------------------------------
        rws1 = safe_float(rws1)
        rws2 = safe_float(rws2)
        rwd1 = safe_float(rwd1)
        rwd2 = safe_float(rwd2)
        log_speed = safe_float(log_speed)
        sog_speed = safe_float(sog_speed)
        heading = safe_float(heading)
        cog_speed = safe_float(cog_speed)

        selected_rws = None
        selected_rwd = None

        # -----------------------------------------------
        # SENSOR SELECTION: AUTO / MANUAL
        # -----------------------------------------------
        if sensor_mode == "AUTO":

            rws1_invalid = (
                rws1 is None or not math.isfinite(rws1)
                or rwd1 is None or not math.isfinite(rwd1)
            )

            rws2_invalid = (
                rws2 is None or not math.isfinite(rws2)
                or rwd2 is None or not math.isfinite(rwd2)
            )

            if rws1_invalid and rws2_invalid:
                selected_rws = None
                selected_rwd = None
                self.sensor_selected = ""

            elif rws1_invalid:
                selected_rws = rws2
                selected_rwd = rwd2
                self.sensor_selected = "STBD"

            elif rws2_invalid:
                selected_rws = rws1
                selected_rwd = rwd1
                self.sensor_selected = "PORT"

            else:
                if rws1 >= rws2:
                    selected_rws = rws1
                    selected_rwd = rwd1
                    self.sensor_selected = "PORT"
                else:
                    selected_rws = rws2
                    selected_rwd = rwd2
                    self.sensor_selected = "STBD"

        else:
            if sensor_selected == "PORT":
                if (
                    rws1 is not None
                    and rwd1 is not None
                    and math.isfinite(rws1)
                    and math.isfinite(rwd1)
                ):
                    selected_rws = rws1
                    selected_rwd = rwd1

            elif sensor_selected == "STBD":
                if (
                    rws2 is not None
                    and rwd2 is not None
                    and math.isfinite(rws2)
                    and math.isfinite(rwd2)
                ):
                    selected_rws = rws2
                    selected_rwd = rwd2

            print(
                f"Mode={sensor_mode} | "
                f"Sensor Selected={sensor_selected} | "
                f"RWS1={rws1}, RWD1={rwd1} | "
                f"RWS2={rws2}, RWD2={rwd2} | "
                f"Selected={selected_rws}, {selected_rwd}"
            )

        # -----------------------------------------------
        # NO VALID RELATIVE WIND DATA
        # Keep the previously calculated values.
        # -----------------------------------------------
        if (
            selected_rws is None
            or selected_rwd is None
            or not math.isfinite(selected_rws)
            or not math.isfinite(selected_rwd)
        ):
            if not hasattr(self, "last_true_wind_speed"):
                self.last_true_wind_speed = 0.0
                self.last_true_wind_angle = 0.0

            return (
                None, None, None, None,
                self.last_true_wind_speed,
                self.last_true_wind_angle
            )

        raw_rws = selected_rws
        raw_rwd = selected_rwd

        # -----------------------------------------------
        # INITIALIZE LAST TRUE WIND VALUES
        # -----------------------------------------------
        if not hasattr(self, "last_true_wind_speed"):
            self.last_true_wind_speed = 0.0
            self.last_true_wind_angle = 0.0

        # -----------------------------------------------
        # RELATIVE WIND AVERAGING
        # One incoming sample per call
        # -----------------------------------------------
        avg_rwd, avg_rws = self.rws_averager.add_value(
            raw_rwd,
            raw_rws
        )

        # -----------------------------------------------
        # RELATIVE WIND HISTORY
        # -----------------------------------------------
        raw_entry = f"{selected_rwd}"
        avg_val = f"{avg_rwd}"

        if not hasattr(self, "rel_wind_history"):
            self.rel_wind_history = []

        self.rel_wind_history.append((raw_entry, avg_val))

        if len(self.rel_wind_history) > 8:
            self.rel_wind_history.pop(0)

        if (
            hasattr(self, "pressure_dir_list")
            and self.pressure_dir_list.isVisible()
        ):
            self.update_pressure_lists()

        # -----------------------------------------------
        # VESSEL SPEED AND HEADING
        # -----------------------------------------------
        if self.current_mode == "GPS":
            vessel_speed = sog_speed
            vessel_deg = cog_speed
        else:
            vessel_speed = log_speed
            vessel_deg = heading

        # -----------------------------------------------
        # TRUE WIND: CALCULATE ONLY ON A NEW AVERAGE
        # -----------------------------------------------
        if self.rws_averager.updated:

            valid_vessel_data = (
                vessel_speed is not None
                and vessel_deg is not None
                and math.isfinite(vessel_speed)
                and math.isfinite(vessel_deg)
            )

            if valid_vessel_data:
                tws, twa = calculate_true_wind(
                    self,
                    avg_rws,
                    avg_rwd,
                    vessel_speed,
                    vessel_deg
                )

                if (
                    tws is not None
                    and twa is not None
                    and math.isfinite(tws)
                    and math.isfinite(twa)
                ):
                    self.last_true_wind_speed = tws
                    self.last_true_wind_angle = twa

                    print(
                        f"NEW TRUE WIND | "
                        f"AVG COUNT={self.rws_averager.count} | "
                        f"AVG RWS={avg_rws:.2f} | "
                        f"AVG RWD={avg_rwd:.2f} | "
                        f"TWS={tws:.2f} | "
                        f"TWA={twa:.2f}"
                    )

                else:
                    print("Invalid true wind calculation; keeping last value.")

            else:
                print(
                    "Invalid vessel speed/heading; "
                    "keeping last true wind until next average."
                )

        # -----------------------------------------------
        # RETURN CURRENT RELATIVE WIND AND HELD TRUE WIND
        # -----------------------------------------------
        return (
            selected_rws,
            selected_rwd,
            avg_rws,
            avg_rwd,
            self.last_true_wind_speed,
            self.last_true_wind_angle
        )

    except Exception as e:
        print(f"Process Wind Data Error: {e}")
        traceback.print_exc()

        return None, None, None, None, None, None

def calculate_true_wind(self, app_speed, app_dir, sog, cog):

        # sog_safe = 0.0001 if sog == 0 else sog

        # tws_sq = (
        #     sog_safe**2 +
        #     app_speed**2 -
        #     2 * sog_safe * app_speed *
        #     math.cos(math.radians(app_dir))
        # )

        # tws = math.sqrt(tws_sq)

        # # Angle via Law of Cosines
        # ratio = (
        #     app_speed**2 -
        #     tws**2 -
        #     sog_safe**2
        # ) / (2 * sog_safe * tws)

        # ratio = max(-1.0, min(1.0, ratio))
        # angle = math.degrees(math.acos(ratio))

        # if app_dir < 0:
        #     twd_raw = cog + 360 - angle
        # elif app_dir > 0:
        #       twd_raw = cog + angle
        # else:
        #     twd_raw = 0.0

        # # Normalise to 0–360°
        # twd = twd_raw - 360 if twd_raw > 360 else twd_raw

        # return tws, twd
    try:
        # 1. Calculate the absolute compass heading of the apparent wind
        # This merges Apparent Wind Direction and Course Over Ground
        awa_absolute = (app_dir + cog) % 360

        # 2. Decompose 
        # Apparent Wind into X and Y vector components
        app_x = app_speed * math.cos(math.radians(awa_absolute))
        app_y = app_speed * math.sin(math.radians(awa_absolute))

        # 3. Decompose Boat Motion (SOG/COG) into X and Y vector components
        boat_x = sog * math.cos(math.radians(cog))
        boat_y = sog * math.sin(math.radians(cog))

        # 4. Subtract boat motion from apparent wind to extract True Wind vectors
        true_x = app_x - boat_x
        true_y = app_y - boat_y

        # 5. Calculate True Wind Speed (Hypotenuse)
        tws = math.sqrt(true_x**2 + true_y**2)

        # 6. Calculate True Wind Direction using atan2 (handles all quadrants & sog=0)
        if tws < 0.001:
            twd = 0.0
        else:
            twd = math.degrees(math.atan2(true_y, true_x)) % 360

        return tws, twd


    except Exception as e:
        print(f"True Wind Calculation Error: {e}")
        traceback.print_exc()
        return None, None