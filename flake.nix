{
  description = "Climate Change Impact Predictor - ML model to predict crop yield impacts";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = nixpkgs.legacyPackages.${system};
        
        # Python environment with ML dependencies
        pythonEnv = pkgs.python3.withPackages (ps: with ps; [
          tensorflow
          scikit-learn
          pandas
          numpy
          matplotlib
          seaborn
          jupyter
          flask
          requests
          plotly
          joblib
        ]);

        # Node.js environment for web frontend
        nodeEnv = pkgs.nodejs_18;
        
      in
      {
        # Development shell
        devShells.default = pkgs.mkShell {
          buildInputs = with pkgs; [
            pythonEnv
            nodeEnv
            yarn
            git
            curl
            jq
          ];

          shellHook = ''
            echo "🌱 Climate Change Impact Predictor Development Environment"
            echo "Python: $(python --version)"
            echo "Node.js: $(node --version)"
            echo "Available commands:"
            echo "  - python src/train_model.py    # Train the ML model"
            echo "  - python src/app.py           # Run the web application"
            echo "  - jupyter notebook            # Start Jupyter for data exploration"
            echo ""
            
            # Create directories if they don't exist
            mkdir -p data/{raw,processed,models}
            mkdir -p src
            mkdir -p web/static/{css,js}
            mkdir -p web/templates
            mkdir -p notebooks
          '';
        };

        # Package for the application
        packages.default = pkgs.stdenv.mkDerivation {
          pname = "climate-change-predictor";
          version = "1.0.0";
          
          src = ./.;
          
          buildInputs = [ pythonEnv nodeEnv ];
          
          buildPhase = ''
            # Install Node.js dependencies if package.json exists
            if [ -f package.json ]; then
              ${nodeEnv}/bin/npm install
              ${nodeEnv}/bin/npm run build
            fi
            
            # Prepare Python application
            mkdir -p $out/bin
            mkdir -p $out/lib/climate-predictor
            
            # Copy source files
            cp -r src/ $out/lib/climate-predictor/
            cp -r web/ $out/lib/climate-predictor/
            cp -r data/ $out/lib/climate-predictor/ || true
          '';
          
          installPhase = ''
            # Create wrapper script for the web app
            cat > $out/bin/climate-predictor << EOF
#!/bin/bash
cd $out/lib/climate-predictor
exec ${pythonEnv}/bin/python src/app.py "\$@"
EOF
            chmod +x $out/bin/climate-predictor
            
            # Create wrapper script for model training
            cat > $out/bin/train-climate-model << EOF
#!/bin/bash
cd $out/lib/climate-predictor
exec ${pythonEnv}/bin/python src/train_model.py "\$@"
EOF
            chmod +x $out/bin/train-climate-model
          '';
        };

        # Apps for easy running
        apps.default = {
          type = "app";
          program = "${self.packages.${system}.default}/bin/climate-predictor";
        };
        
        apps.train = {
          type = "app";
          program = "${self.packages.${system}.default}/bin/train-climate-model";
        };
      });
}