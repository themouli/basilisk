- In Basilisk 2.2.1 through 2.13.0, :ref:`scenarioSatelliteConstellation` offset
  satellites in adjacent planes by ``F`` degrees instead of ``F * 360 / T`` degrees
  (`issue #1794 <https://github.com/AVSLab/basilisk/issues/1794>`__). On affected
  versions, multiply ``F`` by ``360 / T`` where the example sets ``oe.omega``.
