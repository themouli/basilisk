#
#  ISC License
#
#  Copyright (c) 2023, Autonomous Vehicle Systems Lab, University of Colorado at Boulder
#
#  Permission to use, copy, modify, and/or distribute this software for any
#  purpose with or without fee is hereby granted, provided that the above
#  copyright notice and this permission notice appear in all copies.
#
#  THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
#  WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
#  MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
#  ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
#  WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
#  ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
#  OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
#


#
# Basilisk Scenario Script and Integrated Test
#
# Author:   Hanspeter Schaub
# Creation Date:  Dec. 13, 2023
#

import inspect
import os
import sys

import numpy as np
import pytest
from Basilisk.utilities import macros, orbitalMotion, simHelpers

# Get current file path
filename = inspect.getframeinfo(inspect.currentframe()).filename
path = os.path.dirname(os.path.abspath(filename))

sys.path.append(path + '/../../examples')
import scenarioSatelliteConstellation

@pytest.mark.scenarioTest

def test_bskAttitudePointing(show_plots):
    """This function is called by the py.test environment."""
    # each test method requires a single assert method to be called

    testFailCount = 0  # zero unit test result counter
    testMessages = []  # create empty array to store test log messages

    try:
        figureList = scenarioSatelliteConstellation.run(show_plots,
                                                        29994000,   # semi-major axis [m]
                                                        56.0 * macros.D2R,  # orbit inclination [rad]
                                                        24,         # total number of satellites (int)
                                                        3,          # number of orbit planes (int)
                                                        1)          # phasing (int)

        # save the figures to the Doxygen scenario images folder
        for pltName, plt in list(figureList.items()):
            simHelpers.saveScenarioFigure(pltName, plt, path)

    except OSError as err:
        testFailCount += 1
        testMessages.append("scenarioSatelliteConstellation  test are failed.")

    #   print out success message if no error were found
    if testFailCount == 0:
        print("PASSED ")
    else:
        print(testFailCount)
        print(testMessages)

    # each test method requires a single assert method to be called
    # this check below just makes sure no sub-test failures were found
    assert testFailCount < 1, testMessages


@pytest.mark.scenarioTest
@pytest.mark.parametrize("F", [1, 2])
def test_walkerPhasing(monkeypatch, F):
    """
    Check that satellites in adjacent planes are offset by ``F * 360 / T`` degrees.

    The orbit elements are recorded as the scenario places each satellite.

    :param monkeypatch: pytest fixture used to record the orbit elements
    :param F: Walker phasing parameter
    """
    T = 6  # number of satellites
    P = 3  # number of orbit planes
    S = T // P  # number of satellites per plane
    latitudeArguments = []  # [deg]
    elem2rv = orbitalMotion.elem2rv

    def recordElements(mu, elements):
        latitudeArguments.append((elements.omega + elements.f) * macros.R2D)
        return elem2rv(mu, elements)

    monkeypatch.setattr(orbitalMotion, "elem2rv", recordElements)
    scenarioSatelliteConstellation.run(False,
                                       29994000,  # [m] semi-major axis
                                       56.0 * macros.D2R,  # [rad] orbit inclination
                                       T, P, F)

    firstInPlane = np.array(latitudeArguments).reshape(P, S)[:, 0]  # [deg]
    np.testing.assert_allclose(np.diff(firstInPlane), F * 360.0 / T, atol=1e-9)
