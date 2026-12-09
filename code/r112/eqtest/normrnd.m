function r = normrnd(m, s)
% shim: normal random numbers (only used in their simulation branch)
r = m + s.*randn(size(m));
end
