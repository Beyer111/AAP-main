# AAP: Harnessing Angular Geometry in Deep Learning for Protein-Ligand Binding Affinity Prediction

Background: Protein–ligand binding affinity prediction is essential in structure-based drug design, where binding scores guide the selection of promising candidate ligands. Existing deep learning models often use 3D grids, voxelized complexes, or molecular graphs. These representations are resource-intensive and may not capture specific directional interactions. This paper introduces angular geometric features as key descriptors of binding interactions. Seven types of dihedral angles between protein and ligand atoms are extracted to encode orientation and geometry. A fully connected ensemble network, called the Angle-Aware Predictor (AAP), integrates these
features. On CASF-2016, AAP achieves state-of-the-art results with correlation coefficient (R) of 0.872, root mean squared error (RMSE) of 1.072, mean absolute error (MAE) 0.817, standard deviation (SD) of 1.077, and concordance index (CI) of 0.845. On four additional benchmarks, AAP shows consistent improvements ranging from 0.3% to 36%. The angular features are effective, lightweight, and robust. descriptors for binding affinity prediction. These results highlight angular geometry as a valuable direction for future structure-based drug discovery. 


## Environment
conda = 4.8.3 
cuda = 11.6
python = 3.8 and above
pytorch =  1.8.1

## Installation
Ensure you have Python 3.8+ and the following tools installed:
- **Open Babel**: Required for processing ligand SMILES and 3D geometry.
- **HH-suite**: Required for generating HHM (HMM) features for protein sequences.

## Reproduce Paper Results
To reproduce the results for the test sets reported in the paper:
1. Clone the repo: `git clone https://github.com/juliacse06/AAP.git`
2. Install Environment requirements
3. Run the following scripts

## Run & Test
For prediction-
```
  cd AAP/scripts
  python test.py 

  cd fncc_ens
  python FC_test.py
```

## Citation
Rahman, J., Newton, M.A.H., Cader, J.M.A., Islam, M.K.B., Ali, M.E. and Sattar, A., 2026. Harnessing angular geometry in deep learning for protein–ligand binding affinity prediction. Computer Methods and Programs in Biomedicine, 278, p.109282. Doi: https://doi.org/10.1016/j.cmpb.2026.109282

```
@article{rahman2026harnessing,
  title={Harnessing angular geometry in deep learning for protein--ligand binding affinity prediction},
  author={Rahman, Julia and Newton, MA Hakim and Cader, Jiffriya Mohamed Abdul and Islam, Md Khaled Ben and Ali, Mohammed Eunus and Sattar, Abdul},
  journal={Computer Methods and Programs in Biomedicine},
  volume={278},
  pages={109282},
  year={2026},
  publisher={Elsevier}
}
```


## contact
Julia Rahman : j.rahman@griffith.edu.au, julia@cse.ruet.ac.bd
M A Hakim Newton : mahakim.newton@newcastle.edu.au
