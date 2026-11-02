# import traceback
# import logging


# class WindAverager:
#     def __init__(self, count=4, stray_limit=70):
#         self.count = count
#         self.stray_limit = stray_limit

#         # Last accepted direction (reference)
#         self.reference = None

#         self.dir_values = []
#         self.speed_values = []

#         self.avg_dir = 0.0
#         self.avg_speed = 0.0

#         # Speed corresponding to last accepted direction
#         self.last_speed = 0.0

#         # Logger
#         self.logger = logging.getLogger("WindAverager")

#         if not self.logger.handlers:
#             self.logger.setLevel(logging.INFO)

#             handler = logging.FileHandler(
#                 "wind_averager.log",
#                 encoding="utf-8"
#             )


#             formatter = logging.Formatter(
#                 "%(asctime)s | %(message)s",
#                 datefmt="%Y-%m-%d %H:%M:%S"
#             )

#             handler.setFormatter(formatter)
#             self.logger.addHandler(handler)

#     def log(self, msg):
#         self.logger.info(msg)
#     def add_value(self, direction, speed):
#         try:

#             if direction in [None, "", "."] or speed in [None, "", "."]:
#                 return self.avg_dir, self.avg_speed

#             direction = float(direction)
#             speed = float(speed)

#             self.log(f"RECEIVED | DIR={direction:.1f} SPD={speed:.1f}")
#             if self.reference is None:
#                 self.reference = direction
#                 self.last_speed = speed
#                 self.log(f"FIRST ACCEPTED {direction:.1f}")
#                 if self.count == 1:
#                     self.avg_dir = direction
#                     self.avg_speed = speed
#                     self.log(f"AVG=1 | DIR={self.avg_dir:.2f} SPD={self.avg_speed:.2f}")
#                     return self.avg_dir, self.avg_speed

#                 # First sample is always accepted
#                 self.dir_values.append(direction)
#                 self.speed_values.append(speed)

#                 self.log(f"BUFFER={self.dir_values}")

#                 return self.avg_dir, self.avg_speed
#             diff = direction - self.reference

#             if diff > 180:
#                 diff -= 360
#             elif diff < -180:
#                 diff += 360

#             accepted = abs(diff) <= self.stray_limit
#             if accepted:
#                 self.reference = direction
#                 self.last_speed = speed
#                 if self.count == 1:
#                     self.avg_dir = direction
#                     self.avg_speed = speed
#                     self.log(f"AVG=1 ACCEPTED | DIR={direction:.1f} SPD={speed:.1f}")
#                     return self.avg_dir, self.avg_speed

#                 self.dir_values.append(direction)
#                 self.speed_values.append(speed)

#                 self.log(f"ACCEPTED {direction:.1f} BUFFER={self.dir_values}")
#             else:

#                 self.log(f"REJECTED {direction:.1f}")

#                 if self.count == 1:

#                     self.avg_dir = self.reference
#                     self.avg_speed = self.last_speed

#                     self.log(
#                         f"AVG=1 KEEP LAST | DIR={self.reference:.1f} SPD={self.last_speed:.1f}"
#                     )

#                     return self.avg_dir, self.avg_speed

#                 # Duplicate last accepted value
#                 self.dir_values.append(self.reference)
#                 self.speed_values.append(self.last_speed)

#                 self.log(
#                     f"DUPLICATED {self.reference:.1f} BUFFER={self.dir_values}"
#                 )
#             if len(self.dir_values) == self.count:

#                 self.avg_dir = sum(self.dir_values) / self.count
#                 self.avg_speed = sum(self.speed_values) / self.count

#                 self.log(f"AVERAGE COUNT = {self.count}")
#                 self.log(f"DIR VALUES = {self.dir_values}")
#                 self.log(f"SPD VALUES = {self.speed_values}")
#                 self.log(f"AVG DIR = {self.avg_dir:.2f} | AVG SPD = {self.avg_speed:.2f}")              
#                 self.dir_values.clear()
#                 self.speed_values.clear()
#                 self.log("BUFFER RESET = []")

#             return self.avg_dir, self.avg_speed

#         except Exception as e:

#             self.log(f"ERROR | {e}")
#             traceback.print_exc()

#             return self.avg_dir, self.avg_speed
import traceback
import logging


class WindAverager:

    def __init__(self, count=4, stray_limit=70):

        self.count = count
        self.stray_limit = stray_limit

        # Last accepted direction (reference)
        self.reference = None

        # Buffers for the current batch
        self.dir_values = []
        self.speed_values = []

        # Latest calculated averages
        self.avg_dir = 0.0
        self.avg_speed = 0.0

        # Speed corresponding to the last accepted direction
        self.last_speed = 0.0

        # True only when a new average is calculated
        self.updated = False

        # Logger
        self.logger = logging.getLogger("WindAverager")

        if not self.logger.handlers:
            self.logger.setLevel(logging.INFO)

            handler = logging.FileHandler(
                "wind_averager.log",
                encoding="utf-8"
            )

            formatter = logging.Formatter(
                "%(asctime)s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S"
            )

            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

    def log(self, msg):
        self.logger.info(msg)

    def add_value(self, direction, speed):

        # Reset the flag for every incoming sample
        self.updated = False

        try:

            # Ignore invalid values
            if (
                direction in (None, "", ".")
                or speed in (None, "", ".")
            ):
                return self.avg_dir, self.avg_speed

            direction = float(direction)
            speed = float(speed)

            self.log(
                f"RECEIVED | DIR={direction:.1f} "
                f"SPD={speed:.1f}"
            )

            # ------------------------------------------------
            # First sample
            # ------------------------------------------------
            if self.reference is None:

                self.reference = direction
                self.last_speed = speed

                self.log(
                    f"FIRST ACCEPTED {direction:.1f}"
                )

                # Count = 1: update immediately
                if self.count == 1:

                    self.avg_dir = direction
                    self.avg_speed = speed
                    self.updated = True

                    self.log(
                        f"AVG=1 | DIR={self.avg_dir:.2f} "
                        f"SPD={self.avg_speed:.2f}"
                    )

                    return self.avg_dir, self.avg_speed

                # Add the first sample to the batch
                self.dir_values.append(direction)
                self.speed_values.append(speed)

                self.log(
                    f"BUFFER={self.dir_values}"
                )

                return self.avg_dir, self.avg_speed

            # ------------------------------------------------
            # Stray check (circular direction difference)
            # ------------------------------------------------
            diff = direction - self.reference

            if diff > 180:
                diff -= 360
            elif diff < -180:
                diff += 360

            accepted = abs(diff) <= self.stray_limit

            # ------------------------------------------------
            # Accepted sample
            # ------------------------------------------------
            if accepted:

                self.reference = direction
                self.last_speed = speed

                if self.count == 1:

                    self.avg_dir = direction
                    self.avg_speed = speed
                    self.updated = True

                    self.log(
                        f"AVG=1 ACCEPTED | DIR={direction:.1f} "
                        f"SPD={speed:.1f}"
                    )

                    return self.avg_dir, self.avg_speed

                self.dir_values.append(direction)
                self.speed_values.append(speed)

                self.log(
                    f"ACCEPTED {direction:.1f} "
                    f"BUFFER={self.dir_values}"
                )

            # ------------------------------------------------
            # Rejected sample
            # Duplicate the last accepted sample
            # ------------------------------------------------
            else:

                self.log(
                    f"REJECTED {direction:.1f}"
                )

                if self.count == 1:

                    self.avg_dir = self.reference
                    self.avg_speed = self.last_speed
                    self.updated = True

                    self.log(
                        f"AVG=1 KEEP LAST | "
                        f"DIR={self.reference:.1f} "
                        f"SPD={self.last_speed:.1f}"
                    )

                    return self.avg_dir, self.avg_speed

                self.dir_values.append(self.reference)
                self.speed_values.append(self.last_speed)

                self.log(
                    f"DUPLICATED {self.reference:.1f} "
                    f"BUFFER={self.dir_values}"
                )

            # ------------------------------------------------
            # Calculate average after count samples
            # ------------------------------------------------
            if len(self.dir_values) >= self.count:

                # Arithmetic averages, matching your original code
                self.avg_dir = (
                    sum(self.dir_values) / self.count
                )

                self.avg_speed = (
                    sum(self.speed_values) / self.count
                )

                # Signal that a NEW average is available
                self.updated = True

                self.log(
                    f"AVERAGE COUNT = {self.count}"
                )

                self.log(
                    f"DIR VALUES = {self.dir_values}"
                )

                self.log(
                    f"SPD VALUES = {self.speed_values}"
                )

                self.log(
                    f"AVG DIR = {self.avg_dir:.2f} | "
                    f"AVG SPD = {self.avg_speed:.2f}"
                )

                # Start a new batch
                self.dir_values.clear()
                self.speed_values.clear()

                self.log("BUFFER RESET = []")

            return self.avg_dir, self.avg_speed

        except Exception as e:

            self.log(f"ERROR | {e}")
            traceback.print_exc()

            return self.avg_dir, self.avg_speed