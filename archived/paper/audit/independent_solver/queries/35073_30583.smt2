(declare-fun t0 () Real)
(declare-fun t1 () Real)
(declare-fun t2 () Real)
(declare-fun t3 () Real)
(declare-fun t4 () Real)
(declare-fun t5 () Real)
(declare-fun t6 () Real)
(assert (> t0 0.0))
(assert (> t1 0.0))
(assert (> t2 0.0))
(assert (> t3 0.0))
(assert (> t4 0.0))
(assert (> t5 0.0))
(assert (> t6 0.0))
(assert (let ((a!1 (+ (* (+ (* t0 t3 t4 t5 t6) (* t0 t2 t5 t6 t6) (* t1 t3 t5 t5 t6))
                 (+ (* t0 t3 t4 t4 t5 t6)
                    (* t0 t3 t4 t5 t5 t6)
                    (* t0 t3 t4 t5 t6 t6)))
              (* (- 1.0)
                 (+ (* t0 t0 t3 t4 t4 t6)
                    (* t0 t0 t3 t4 t5 t6)
                    (* t0 t1 t3 t4 t5 t6))
                 (+ (* t0 t3 t3 t4 t4 t5)
                    (* t0 t2 t3 t4 t5 t6)
                    (* t0 t3 t3 t4 t5 t6))))))
  (and (= a!1 0.0))))
(assert (let ((a!1 (+ (* (+ (* t0 t3 t4 t5 t6) (* t0 t2 t5 t6 t6))
                 (+ (* t0 t3 t4 t4 t5 t6) (* t0 t3 t4 t5 t5 t6)))
              (* (- 1.0)
                 (+ (* t0 t0 t3 t4 t4 t6) (* t0 t0 t3 t4 t5 t6))
                 (+ (* t0 t3 t3 t4 t4 t5) (* t0 t2 t3 t4 t5 t6))))))
  (or (distinct a!1 0.0)
      (distinct (+ (* t0 t1 t3 t3 t4 t5 t5 t5 t6 t6 t6)
                   (* (- 1.0) t0 t0 t1 t3 t3 t3 t4 t4 t5 t5 t6 t6))
                0.0))))
(assert (let ((a!1 (+ (* (+ (* t0 t3 t4 t5 t6) (* t1 t3 t5 t5 t6))
                 (+ (* t0 t3 t4 t4 t5 t6) (* t0 t3 t4 t5 t6 t6)))
              (* (- 1.0)
                 (+ (* t0 t0 t3 t4 t4 t6) (* t0 t1 t3 t4 t5 t6))
                 (+ (* t0 t3 t3 t4 t4 t5) (* t0 t3 t3 t4 t5 t6))))))
  (or (distinct a!1 0.0)
      (distinct (+ (* t0 t0 t2 t3 t4 t5 t5 t5 t6 t6 t6)
                   (* (- 1.0) t0 t0 t0 t2 t3 t3 t4 t4 t5 t5 t6 t6))
                0.0))))
(assert (or (distinct (+ (* t0 t0 t3 t3 t4 t4 t4 t5 t5 t6 t6)
                 (* (- 1.0) t0 t0 t0 t3 t3 t3 t4 t4 t4 t4 t5 t6))
              0.0)
    (distinct (+ (* t0 t0 t2 t3 t4 t5 t5 t5 t6 t6 t6)
                 (* (- 1.0) t0 t0 t0 t2 t3 t3 t4 t4 t5 t5 t6 t6))
              0.0)
    (distinct (+ (* t0 t1 t3 t3 t4 t5 t5 t5 t6 t6 t6)
                 (* (- 1.0) t0 t0 t1 t3 t3 t3 t4 t4 t5 t5 t6 t6))
              0.0)
    (distinct 0.0 0.0)))
(assert (let ((a!1 (+ (* (+ (* t0 t3 t3 t4 t5 t6) (* t0 t3 t4 t5 t6 t6))
                 (+ (* t0 t3 t4 t5 t6)
                    (* t0 t2 t5 t6 t6)
                    (* t0 t0 t3 t4 t4 t6)
                    (* t0 t0 t3 t4 t5 t6)))
              (* (- 1.0)
                 (+ (* t1 t3 t5 t5 t6) (* t0 t1 t3 t4 t5 t6))
                 (+ (* t0 t3 t3 t4 t4 t5)
                    (* t0 t2 t3 t4 t5 t6)
                    (* t0 t3 t4 t4 t5 t6)
                    (* t0 t3 t4 t5 t5 t6))))))
  (or (distinct a!1 0.0))))
(assert (let ((a!1 (+ (* t0 t3 t3 t4 t5 t6 (+ (* t0 t3 t4 t5 t6) (* t0 t2 t5 t6 t6)))
              (* (- 1.0)
                 t1
                 t3
                 t5
                 t5
                 t6
                 (+ (* t0 t3 t3 t4 t4 t5) (* t0 t2 t3 t4 t5 t6)))))
      (a!2 (+ (* t0
                 t3
                 t4
                 t5
                 t6
                 t6
                 (+ (* t0 t0 t3 t4 t4 t6) (* t0 t0 t3 t4 t5 t6)))
              (* (- 1.0)
                 t0
                 t1
                 t3
                 t4
                 t5
                 t6
                 (+ (* t0 t3 t4 t4 t5 t6) (* t0 t3 t4 t5 t5 t6))))))
  (or (distinct a!1 0.0) (distinct a!2 0.0))))
(assert (let ((a!1 (+ (* (+ (* t0 t3 t4 t5 t6) (* t0 t0 t3 t4 t4 t6))
                 (+ (* t0 t3 t3 t4 t5 t6) (* t0 t3 t4 t5 t6 t6)))
              (* (- 1.0)
                 (+ (* t1 t3 t5 t5 t6) (* t0 t1 t3 t4 t5 t6))
                 (+ (* t0 t3 t3 t4 t4 t5) (* t0 t3 t4 t4 t5 t6))))))
  (or (distinct a!1 0.0) (distinct 0.0 0.0))))
(assert (or (distinct (+ (* t0 t0 t3 t3 t3 t4 t4 t5 t5 t6 t6)
                 (* (- 1.0) t0 t1 t3 t3 t3 t4 t4 t5 t5 t5 t6))
              0.0)
    (distinct 0.0 0.0)
    (distinct (+ (* t0 t0 t0 t3 t3 t4 t4 t4 t5 t6 t6 t6)
                 (* (- 1.0) t0 t0 t1 t3 t3 t4 t4 t4 t5 t5 t6 t6))
              0.0)
    (distinct 0.0 0.0)))
(assert (let ((a!1 (+ (* (+ (* t0 t2 t3 t4 t5 t6) (* t0 t3 t4 t5 t5 t6))
                 (+ (* t0 t3 t4 t5 t6)
                    (* t1 t3 t5 t5 t6)
                    (* t0 t0 t3 t4 t4 t6)
                    (* t0 t1 t3 t4 t5 t6)))
              (* (- 1.0)
                 (+ (* t0 t2 t5 t6 t6) (* t0 t0 t3 t4 t5 t6))
                 (+ (* t0 t3 t3 t4 t4 t5)
                    (* t0 t3 t3 t4 t5 t6)
                    (* t0 t3 t4 t4 t5 t6)
                    (* t0 t3 t4 t5 t6 t6))))))
  (and (= a!1 0.0))))
(assert (let ((a!1 (+ (* t0 t2 t3 t4 t5 t6 (+ (* t0 t3 t4 t5 t6) (* t1 t3 t5 t5 t6)))
              (* (- 1.0)
                 t0
                 t2
                 t5
                 t6
                 t6
                 (+ (* t0 t3 t3 t4 t4 t5) (* t0 t3 t3 t4 t5 t6)))))
      (a!2 (+ (* t0
                 t3
                 t4
                 t5
                 t5
                 t6
                 (+ (* t0 t0 t3 t4 t4 t6) (* t0 t1 t3 t4 t5 t6)))
              (* (- 1.0)
                 t0
                 t0
                 t3
                 t4
                 t5
                 t6
                 (+ (* t0 t3 t4 t4 t5 t6) (* t0 t3 t4 t5 t6 t6))))))
  (or (distinct a!1 0.0) (distinct a!2 0.0))))
(assert (let ((a!1 (+ (* (+ (* t0 t3 t4 t5 t6) (* t0 t0 t3 t4 t4 t6))
                 (+ (* t0 t2 t3 t4 t5 t6) (* t0 t3 t4 t5 t5 t6)))
              (* (- 1.0)
                 (+ (* t0 t2 t5 t6 t6) (* t0 t0 t3 t4 t5 t6))
                 (+ (* t0 t3 t3 t4 t4 t5) (* t0 t3 t4 t4 t5 t6))))))
  (or (distinct a!1 0.0) (distinct 0.0 0.0))))
(assert (and (= 0.0 0.0) (= 0.0 0.0) (= 0.0 0.0) (= 0.0 0.0)))
(assert (let ((a!1 (+ (* (+ (* t0 t1 t3 t4 t5 t6) (* t0 t3 t4 t5 t6 t6))
                 (+ (* t0 t3 t4 t5 t6)
                    (* t0 t2 t5 t6 t6)
                    (* t0 t3 t3 t4 t4 t5)
                    (* t0 t2 t3 t4 t5 t6)))
              (* (- 1.0)
                 (+ (* t1 t3 t5 t5 t6) (* t0 t3 t3 t4 t5 t6))
                 (+ (* t0 t0 t3 t4 t4 t6)
                    (* t0 t0 t3 t4 t5 t6)
                    (* t0 t3 t4 t4 t5 t6)
                    (* t0 t3 t4 t5 t5 t6))))))
  (or (distinct a!1 0.0))))
(assert (let ((a!1 (+ (* t0 t1 t3 t4 t5 t6 (+ (* t0 t3 t4 t5 t6) (* t0 t2 t5 t6 t6)))
              (* (- 1.0)
                 t1
                 t3
                 t5
                 t5
                 t6
                 (+ (* t0 t0 t3 t4 t4 t6) (* t0 t0 t3 t4 t5 t6)))))
      (a!2 (+ (* t0
                 t3
                 t4
                 t5
                 t6
                 t6
                 (+ (* t0 t3 t3 t4 t4 t5) (* t0 t2 t3 t4 t5 t6)))
              (* (- 1.0)
                 t0
                 t3
                 t3
                 t4
                 t5
                 t6
                 (+ (* t0 t3 t4 t4 t5 t6) (* t0 t3 t4 t5 t5 t6))))))
  (or (distinct a!1 0.0) (distinct a!2 0.0))))
(assert (let ((a!1 (+ (* (+ (* t0 t3 t4 t5 t6) (* t0 t3 t3 t4 t4 t5))
                 (+ (* t0 t1 t3 t4 t5 t6) (* t0 t3 t4 t5 t6 t6)))
              (* (- 1.0)
                 (+ (* t1 t3 t5 t5 t6) (* t0 t3 t3 t4 t5 t6))
                 (+ (* t0 t0 t3 t4 t4 t6) (* t0 t3 t4 t4 t5 t6))))))
  (or (distinct a!1 0.0) (distinct 0.0 0.0))))
(assert (and (= 0.0 0.0) (= 0.0 0.0) (= 0.0 0.0) (= 0.0 0.0)))
(assert (let ((a!1 (+ (* (+ (* t0 t0 t3 t4 t5 t6) (* t0 t3 t4 t5 t5 t6))
                 (+ (* t0 t3 t4 t5 t6)
                    (* t1 t3 t5 t5 t6)
                    (* t0 t3 t3 t4 t4 t5)
                    (* t0 t3 t3 t4 t5 t6)))
              (* (- 1.0)
                 (+ (* t0 t2 t5 t6 t6) (* t0 t2 t3 t4 t5 t6))
                 (+ (* t0 t0 t3 t4 t4 t6)
                    (* t0 t1 t3 t4 t5 t6)
                    (* t0 t3 t4 t4 t5 t6)
                    (* t0 t3 t4 t5 t6 t6))))))
  (or (distinct a!1 0.0))))
(assert (let ((a!1 (+ (* t0 t0 t3 t4 t5 t6 (+ (* t0 t3 t4 t5 t6) (* t1 t3 t5 t5 t6)))
              (* (- 1.0)
                 t0
                 t2
                 t5
                 t6
                 t6
                 (+ (* t0 t0 t3 t4 t4 t6) (* t0 t1 t3 t4 t5 t6)))))
      (a!2 (+ (* t0
                 t3
                 t4
                 t5
                 t5
                 t6
                 (+ (* t0 t3 t3 t4 t4 t5) (* t0 t3 t3 t4 t5 t6)))
              (* (- 1.0)
                 t0
                 t2
                 t3
                 t4
                 t5
                 t6
                 (+ (* t0 t3 t4 t4 t5 t6) (* t0 t3 t4 t5 t6 t6))))))
  (or (distinct a!1 0.0) (distinct a!2 0.0))))
(assert (let ((a!1 (+ (* (+ (* t0 t3 t4 t5 t6) (* t0 t3 t3 t4 t4 t5))
                 (+ (* t0 t0 t3 t4 t5 t6) (* t0 t3 t4 t5 t5 t6)))
              (* (- 1.0)
                 (+ (* t0 t2 t5 t6 t6) (* t0 t2 t3 t4 t5 t6))
                 (+ (* t0 t0 t3 t4 t4 t6) (* t0 t3 t4 t4 t5 t6))))))
  (or (distinct a!1 0.0) (distinct 0.0 0.0))))
(assert (or (distinct (+ (* t0 t0 t0 t3 t3 t4 t4 t5 t5 t6 t6)
                 (* (- 1.0) t0 t0 t0 t2 t3 t4 t4 t5 t6 t6 t6))
              0.0)
    (distinct 0.0 0.0)
    (distinct (+ (* t0 t0 t3 t3 t3 t4 t4 t4 t5 t5 t5 t6)
                 (* (- 1.0) t0 t0 t2 t3 t3 t4 t4 t4 t5 t5 t6 t6))
              0.0)
    (distinct 0.0 0.0)))
(assert (let ((a!1 (distinct (* (- 1.0)
                        (+ (* t0 t2 t5 t6 t6)
                           (* t0 t0 t3 t4 t5 t6)
                           (* t0 t2 t3 t4 t5 t6)
                           (* t0 t3 t4 t5 t5 t6))
                        (+ (* t1 t3 t5 t5 t6)
                           (* t0 t1 t3 t4 t5 t6)
                           (* t0 t3 t3 t4 t5 t6)
                           (* t0 t3 t4 t5 t6 t6)))
                     0.0)))
  (or a!1)))
(assert (let ((a!1 (distinct (* (- 1.0)
                        (+ (* t0 t2 t5 t6 t6) (* t0 t0 t3 t4 t5 t6))
                        (+ (* t1 t3 t5 t5 t6) (* t0 t1 t3 t4 t5 t6)))
                     0.0))
      (a!2 (distinct (* (- 1.0)
                        (+ (* t0 t2 t3 t4 t5 t6) (* t0 t3 t4 t5 t5 t6))
                        (+ (* t0 t3 t3 t4 t5 t6) (* t0 t3 t4 t5 t6 t6)))
                     0.0)))
  (or a!1 a!2)))
(assert (let ((a!1 (distinct (* (- 1.0)
                        (+ (* t0 t2 t5 t6 t6) (* t0 t2 t3 t4 t5 t6))
                        (+ (* t1 t3 t5 t5 t6) (* t0 t3 t3 t4 t5 t6)))
                     0.0))
      (a!2 (distinct (* (- 1.0)
                        (+ (* t0 t0 t3 t4 t5 t6) (* t0 t3 t4 t5 t5 t6))
                        (+ (* t0 t1 t3 t4 t5 t6) (* t0 t3 t4 t5 t6 t6)))
                     0.0)))
  (or a!1 a!2)))
(assert (or (distinct (* (- 1.0) t0 t1 t2 t3 t5 t5 t5 t6 t6 t6) 0.0)
    (distinct (* (- 1.0) t0 t0 t0 t1 t3 t3 t4 t4 t5 t5 t6 t6) 0.0)
    (distinct (* (- 1.0) t0 t0 t2 t3 t3 t3 t4 t4 t5 t5 t6 t6) 0.0)
    (distinct (* (- 1.0) t0 t0 t3 t3 t4 t4 t5 t5 t5 t6 t6 t6) 0.0)))

(check-sat)
