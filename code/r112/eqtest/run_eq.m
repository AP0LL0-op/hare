addpath('ORIGINAL_Brain2021Code/functionCodes'); S = load('cases.mat'); out = struct();
fn = fieldnames(S);
for k = 1:numel(fn)
  c = S.(fn{k}); input = struct();
  input.PE = c.PE(:); input.UP = c.UP(:); input.nn = c.nn(:); input.newBlock = logical(c.newBlock(:));
  input.driftBlock = logical(c.odd(:)); input.driftRate = double(c.odd(:));
  input.whichParams = logical([1 1 0 1 1 1 0 1 1 0 1 1 1]); sp = [.1, 1, 0, 0, 0, .01, 0, 0, 0, 4, .1, .1, 0];
  sp(input.whichParams) = c.x; input.startPoint = sp; input.computeNLLflag = true; input.usePrior = false;
  input.useNorm = true; input.justZero = true; input.unifMix = .05; input.skipLike = false(size(input.PE)); input.justPE = false;
  o = fitFrugFunSchiz_selectBin(input); out.(fn{k}) = o.allLogLike;
end
save('-mat7-binary', 'oct_out.mat', '-struct', 'out');
