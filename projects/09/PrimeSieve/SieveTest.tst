load,
output-file SieveTest.out,
compare-to SieveTest.cmp,
output-list RAM[8000]%D1.6.1 RAM[8001]%D1.6.1 RAM[8002]%D1.6.1 RAM[8003]%D1.6.1 RAM[8004]%D1.6.1;
repeat 1000000 {
  vmstep;
}
output;
