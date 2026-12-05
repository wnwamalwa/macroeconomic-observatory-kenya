$title Kenya SAM Multiplier Model, 2024 (prototype)

$onText
Kenya SAM multiplier model
Author: Noah Wamalwa Wasike

Reads a prototype 2024 macro Social Accounting Matrix for Kenya (KSh billion),
computes accounting (SAM) multipliers, compares them with Leontief Type I
multipliers, and simulates the economy-wide spillovers of school-meals
spending in the style of the Food4Education programme.

Endogenous accounts: 8 production sectors, labour, capital, households and
enterprises. Exogenous accounts: government, savings-investment and rest of
the world. A spending injection therefore works through production linkages
AND through factor incomes and household consumption, until it leaks out as
taxes, savings and imports.

Run from this folder:   gams kenya_sam_multipliers.gms
Outputs:                 multipliers.csv, f4e_impacts.csv, results.gdx
$offText

Sets
   ac   'SAM accounts'
        / agr, man, con, trd, trn, fin, ict, pub, lab, cap, hh, ent, gov, si, row /
   en(ac)  'endogenous accounts'  / agr, man, con, trd, trn, fin, ict, pub, lab, cap, hh, ent /
   ex(ac)  'exogenous accounts'   / gov, si, row /
   sec(en) 'production sectors'   / agr, man, con, trd, trn, fin, ict, pub /
   fac(en) 'factors'              / lab, cap /;

Alias (ac,acp), (en,enp,inj), (sec,secp,sj);

$include sam_data.inc

* ------------------------------------------------------------------ checks
Parameters
   rowtot(ac) 'receipts (row totals)'
   coltot(ac) 'expenditures (column totals)'
   imbal(ac)  'receipts minus expenditures';

rowtot(ac)  = sum(acp, SAM(ac,acp));
coltot(acp) = sum(ac,  SAM(ac,acp));
imbal(ac)   = rowtot(ac) - coltot(ac);
* values are stored to 3 decimals, so allow for rounding (KSh bn)
abort$(smax(ac, abs(imbal(ac))) > 0.05) "SAM is not balanced", imbal;

* ------------------------------------------------------------------ coefficients
Parameter A(ac,acp) 'average expenditure propensities (column shares)';
A(ac,acp)$coltot(acp) = SAM(ac,acp) / coltot(acp);

* ------------------------------------------------------------------ SAM model
* Y = A_nn * Y + z   solved for each unit injection gives the multiplier matrix
Parameter z(en) 'exogenous injection into endogenous accounts (KSh bn)';
Variable  Y(en) 'income of endogenous accounts (KSh bn)';
Equation  balY(en) 'income = endogenous spending + injection';

balY(en).. Y(en) =e= sum(enp, A(en,enp)*Y(enp)) + z(en);
Model sammod / balY /;

* ------------------------------------------------------------------ Leontief Type I model
Parameter zx(sec) 'final demand injection (KSh bn)';
Variable  XO(sec) 'gross output of sectors (KSh bn)';
Equation  balX(sec);

balX(sec).. XO(sec) =e= sum(secp, A(sec,secp)*XO(secp)) + zx(sec);
Model iomod / balX /;

option limRow = 0, limCol = 0, solPrint = off;

* CNS model status: 15 = solved unique, 16 = solved

* ------------------------------------------------------------------ multiplier matrices
Parameters
   M(en,enp)    'SAM multiplier matrix'
   L(sec,secp)  'Leontief Type I inverse';

loop(inj,
   z(en)  = 0;
   z(inj) = 1;
   Y.l(en) = 1;
   solve sammod using cns;
   abort$(sammod.modelStat <> 15 and sammod.modelStat <> 16) "SAM model did not solve";
   M(en,inj) = Y.l(en);
);

loop(sj,
   zx(sec) = 0;
   zx(sj)  = 1;
   XO.l(sec) = 1;
   solve iomod using cns;
   abort$(iomod.modelStat <> 15 and iomod.modelStat <> 16) "IO model did not solve";
   L(sec,sj) = XO.l(sec);
);

Parameter mult(sec,*) 'multipliers per KSh 1 of extra demand for each sector';
mult(secp,'output_SAM')  = sum(sec, M(sec,secp));
mult(secp,'output_IO')   = sum(sec, L(sec,secp));
mult(secp,'gdp_SAM')     = sum(fac, M(fac,secp));
mult(secp,'hhinc_SAM')   = M('hh',secp);
mult(secp,'induced_pct') = 100*(mult(secp,'output_SAM') - mult(secp,'output_IO'))
                           / mult(secp,'output_SAM');
display mult;

* ------------------------------------------------------------------ Food4Education scenario
* Illustrative: KSh 10 billion a year of school-meals spending. Replace the budget
* and the purchase shares with the programme's actual procurement data.
Scalar budget 'school-meals spending, KSh billion' / 10 /;

Parameter f4e(sec) 'composition of school-meals spending (shares, sum to 1)'
   / agr 0.50, man 0.25, trd 0.08, trn 0.07, pub 0.10 /;
abort$(abs(sum(sec, f4e(sec)) - 1) > 1e-9) "f4e shares must sum to 1";

z(en)   = 0;
z(sec)  = budget*f4e(sec);
Y.l(en) = 1;
solve sammod using cns;
abort$(sammod.modelStat <> 15 and sammod.modelStat <> 16) "scenario did not solve";

Parameter impact(*,*) 'Food4Education spillovers (KSh billion)';
impact(sec,'output')        = Y.l(sec);
impact('total','output')    = sum(sec, Y.l(sec));
impact('total','gdp')       = sum(fac, Y.l(fac));
impact('total','labour')    = Y.l('lab');
impact('total','hh_income') = Y.l('hh');
* leakages: every shilling injected ends up in an exogenous account
impact('leak','tax_gov')    = sum(en, A('gov',en)*Y.l(en));
impact('leak','savings')    = sum(en, A('si',en)*Y.l(en));
impact('leak','imports')    = sum(en, A('row',en)*Y.l(en));
impact('leak','total')      = impact('leak','tax_gov') + impact('leak','savings')
                            + impact('leak','imports');
abort$(abs(impact('leak','total') - budget) > 1e-4) "leakages do not add up to the injection";
display impact;

* ------------------------------------------------------------------ outputs
File fm / 'multipliers.csv' /;
fm.pc = 5; fm.nd = 4;
put fm 'sector','output_SAM','output_IO','gdp_SAM','hhinc_SAM','induced_pct' /;
loop(sec,
   put sec.tl, mult(sec,'output_SAM'), mult(sec,'output_IO'), mult(sec,'gdp_SAM'),
       mult(sec,'hhinc_SAM'), mult(sec,'induced_pct') /;
);
putClose fm;

File fi / 'f4e_impacts.csv' /;
fi.pc = 5; fi.nd = 4;
put fi 'item','ksh_bn' /;
loop(sec, put sec.tl, impact(sec,'output') /;);
put 'total_output', impact('total','output') /;
put 'gdp', impact('total','gdp') /;
put 'labour_income', impact('total','labour') /;
put 'household_income', impact('total','hh_income') /;
put 'tax_revenue', impact('leak','tax_gov') /;
put 'savings', impact('leak','savings') /;
put 'imports', impact('leak','imports') /;
putClose fi;

execute_unload 'results.gdx', SAM, A, M, L, mult, impact;
