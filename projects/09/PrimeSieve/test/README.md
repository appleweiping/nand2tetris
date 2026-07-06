# Headless verification of PrimeSieve

`SieveTest.jack` pokes measurable sieve results into RAM so the algorithm can be
checked without keyboard/screen. To run it in the VMEmulator:

```bash
bash ../../../scripts/verify_p9.sh
```

The script compiles the PrimeSieve `.jack` sources, assembles a test directory
containing the compiled `.vm`, the official OS `.vm` files (from `tools/OS`), a
driver `Sys.vm`/`Main.vm` that calls `SieveTest.main`, and runs `SieveTest.tst`
in the VMEmulator. Expected result:

    RAM[8000]=25  RAM[8001]=1  RAM[8002]=0  RAM[8003]=1  RAM[8004]=0
    (25 primes <=100; 97 prime; 91 composite; 2 prime; 1 not prime)
