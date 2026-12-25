import math
import unittest
import hermite as hm

class ProfileTests(unittest.TestCase):
    def checkLimits(self, pts, c):
        v, w = hm.calcProfile(pts, c)
        t = hm.timeToAr(pts, v)
        self.assertEqual((t[0], v[0], v[-1], w[0], w[-1]), (0, 0, 0, 0, 0))
        for i in range(1, len(pts)):
            dt = t[i] - t[i-1]
            self.assertGreater(dt, 0)
            self.assertAlmostEqual(w[i], v[i]*c[i])
            self.assertLessEqual(abs(w[i]), 12*math.pi + 1e-7)
            self.assertLessEqual(abs(v[i]-v[i-1])/dt, 2971.8 + 1e-6)
            self.assertLessEqual(abs(w[i]-w[i-1])/dt, 6*math.pi + 1e-6)
        return v, w

    def testStraight(self):
        pts = [(i, 0) for i in range(101)]
        v, w = self.checkLimits(pts, [0]*101)
        self.assertAlmostEqual(v[50], math.sqrt(2*2971.8*50))
        self.assertAlmostEqual(hm.timeToAr(pts, v)[-1], 2*math.sqrt(100/2971.8))
        self.assertEqual(w, [0]*101)

    def testCircle(self):
        pts = [(50*math.cos(i/50), 50*math.sin(i/50)) for i in range(101)]
        v, w = self.checkLimits(pts, [1/50]*101)
        self.assertAlmostEqual(v[50], math.sqrt(2*50*6*math.pi*50*math.dist(*pts[:2])), places=5)
        self.assertAlmostEqual(w[50], v[50]/50)

    def testChangeDirection(self):
        pts = [(i, 0) for i in range(101)]
        c = [0.04]*50 + [-0.02]*51
        v, w = self.checkLimits(pts, c)
        self.assertGreater(w[49], 0)
        self.assertLess(w[50], 0)

    def testParabola(self):
        #x = 10t, y = 10t^2
        for res in (15, 50):
            hm.loadUserPos([(0, 0), (10, 10)])
            hm.loadCtrlPos([(10, 0), (10, 20)])
            pts = hm.calcPts(res)
            self.assertEqual(len(hm.mar), res+1)
            self.assertEqual((pts[0], pts[-1]), ((0, 0), (10, 10)))
            sign = -1 if hm.config.flipXY else 1
            self.assertAlmostEqual(hm.car[0], sign*0.2)
            self.assertAlmostEqual(hm.car[-1], sign*0.2/5**1.5)
            self.checkLimits(pts, hm.car)

if __name__ == "__main__":
    unittest.main()
